"""Fungsi bersama klasifikasi daun cabai rawit (audit gelombang 3).

Satu sumber kebenaran untuk pemetaan folder-label-nama kelas dan
parameter preprocessing, dipakai pelatihan (run.py), GUI klasifikasi
(gui_klasifikasi.py), dan pratinjau segmentasi (upload_image.py).

Taksonomi kanonis mengikuti folder dataset yang benar-benar ada dan
label pelatihan lama: folder_matang=0, folder_muda=1, folder_busuk=2.
Nama tampil lama "Sehat/Kering" tidak dipakai lagi karena tidak cocok
dengan folder/label latih (issue #2). Mengganti makna kelas di luar
penyelarasan ini adalah keputusan pemilik.

Modul ini tidak mengimpor cv2/numpy/sklearn di level modul agar bisa
diuji dengan stub dan diimpor tanpa melatih model (issue #3, #10).
"""
import hashlib
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# (label, folder dataset, nama tampil)
KELAS = (
    (0, "folder_matang", "Daun Cabai Rawit Matang"),
    (1, "folder_muda", "Daun Cabai Rawit Muda"),
    (2, "folder_busuk", "Daun Cabai Rawit Busuk"),
)
FOLDER_UJI = "folder_test"
IMAGE_SIZE = (128, 128)
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")
MODEL_FILENAME = "svm_model.joblib"
# Ambang margin keputusan di bawah ini ditandai "tidak yakin" di GUI.
# Ini heuristik tampilan, bukan probabilitas terkalibrasi (issue #17).
MARGIN_TIDAK_YAKIN = 0.1


def nama_kelas(label):
    for nilai, _folder, nama in KELAS:
        if nilai == label:
            return nama
    return "Kelas tidak dikenali"


def folder_kelas(label, base_dir=BASE_DIR):
    for nilai, folder, _nama in KELAS:
        if nilai == label:
            return os.path.join(base_dir, folder)
    raise ValueError("label kelas tidak dikenal: %r" % (label,))


def iter_image_paths(folder_path):
    """Path gambar terurut; berkas non-gambar dan subfolder dilewati."""
    paths = []
    for name in sorted(os.listdir(folder_path)):
        path = os.path.join(folder_path, name)
        if os.path.isfile(path) and name.lower().endswith(IMAGE_EXTENSIONS):
            paths.append(path)
    return paths


def letterbox_geometry(width, height, target=IMAGE_SIZE):
    """Geometri resize mempertahankan aspek rasio (opsi issue #15).

    Mengembalikan (lebar_baru, tinggi_baru, pad_x, pad_y). Preprocessing
    bawaan tetap resize paksa agar cocok dengan model tersimpan lama;
    letterbox hanya dipakai bila dipilih eksplisit untuk ablation.
    """
    if width <= 0 or height <= 0:
        raise ValueError("ukuran gambar harus positif")
    tw, th = target
    scale = min(tw / width, th / height)
    new_w = max(1, round(width * scale))
    new_h = max(1, round(height * scale))
    return new_w, new_h, (tw - new_w) // 2, (th - new_h) // 2


def preprocess_image(gray_image, cv2_module=None, image_size=IMAGE_SIZE,
                     letterbox=False):
    """Segmentasi yang sama persis untuk latih, klasifikasi, pratinjau.

    Threshold adaptif MEAN (bukan Gaussian) sesuai pelatihan lama
    (issue #6). gray_image adalah array grayscale hasil cv2.imread.
    """
    if cv2_module is None:
        import cv2 as cv2_module
    if gray_image is None:
        raise ValueError("gambar tidak terbaca (None)")
    if letterbox:
        height, width = gray_image.shape[:2]
        new_w, new_h, pad_x, pad_y = letterbox_geometry(width, height,
                                                        image_size)
        resized = cv2_module.resize(gray_image, (new_w, new_h))
        pad_bottom = image_size[1] - new_h - pad_y
        pad_right = image_size[0] - new_w - pad_x
        image = cv2_module.copyMakeBorder(
            resized, pad_y, pad_bottom, pad_x, pad_right,
            cv2_module.BORDER_CONSTANT, value=255)
    else:
        image = cv2_module.resize(gray_image, image_size)
    return cv2_module.adaptiveThreshold(
        image, 255, cv2_module.ADAPTIVE_THRESH_MEAN_C,
        cv2_module.THRESH_BINARY, 11, 2)


def load_image_file(path, cv2_module=None, image_size=IMAGE_SIZE):
    """Baca satu berkas -> gambar segmentasi 2D, atau None bila gagal."""
    if cv2_module is None:
        import cv2 as cv2_module
    gray = cv2_module.imread(path, cv2_module.IMREAD_GRAYSCALE)
    if gray is None:
        return None
    return preprocess_image(gray, cv2_module=cv2_module,
                            image_size=image_size)


def load_images(folder_path, label, image_size=IMAGE_SIZE, cv2_module=None):
    """Muat folder gambar terurut dan tahan berkas rusak (issue #4).

    Mengembalikan (images, labels, paths, skipped): paths sejajar dengan
    images agar prediksi tertelusur ke nama berkas; skipped berisi path
    gambar yang gagal dibaca.
    """
    if cv2_module is None:
        import cv2 as cv2_module
    images, labels, paths, skipped = [], [], [], []
    for path in iter_image_paths(folder_path):
        segmented = load_image_file(path, cv2_module=cv2_module,
                                    image_size=image_size)
        if segmented is None:
            skipped.append(path)
            continue
        images.append(segmented)
        labels.append(label)
        paths.append(path)
    return images, labels, paths, skipped


def load_dataset(base_dir=BASE_DIR, cv2_module=None):
    """Muat tiga folder kelas kanonis. Mengembalikan dict berisi
    images/labels/paths/skipped gabungan."""
    images, labels, paths, skipped = [], [], [], []
    for label, folder, _nama in KELAS:
        imgs, labs, pths, skips = load_images(
            os.path.join(base_dir, folder), label, cv2_module=cv2_module)
        images += imgs
        labels += labs
        paths += pths
        skipped += skips
    return {"images": images, "labels": labels, "paths": paths,
            "skipped": skipped}


def predict_with_margin(model, features):
    """Prediksi satu sampel + margin keputusan (issue #17).

    Mengembalikan (label, margin_atau_None, yakin). Margin adalah selisih
    skor decision_function kelas terpilih dengan pesaing terdekat; model
    tanpa decision_function menghasilkan margin None dan yakin False.
    """
    label = model.predict(features)[0]
    decision = getattr(model, "decision_function", None)
    if decision is None:
        return label, None, False
    scores = decision(features)
    row = scores[0] if hasattr(scores, "__len__") else scores
    values = [float(v) for v in row]
    classes = list(getattr(model, "classes_", range(len(values))))
    if label in classes and len(values) > 1:
        idx = classes.index(label)
        best_other = max(v for i, v in enumerate(values) if i != idx)
        margin = values[idx] - best_other
    elif len(values) == 1:
        margin = abs(values[0])
    else:
        return label, None, False
    return label, margin, margin >= MARGIN_TIDAK_YAKIN


def model_path(base_dir=BASE_DIR):
    return os.path.join(base_dir, MODEL_FILENAME)


def verify_model_hash(path):
    """Verifikasi sidecar .sha256 sebelum joblib.load (audit #7)."""
    hash_path = path + ".sha256"
    with open(hash_path, encoding="utf-8") as fh:
        expected = fh.read().split()[0].strip()
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError("Hash model tidak cocok; model tidak dimuat.")
    return True


def load_saved_model(base_dir=BASE_DIR):
    """Muat model tersimpan dari direktori aplikasi sesudah hash cocok.

    Mengembalikan None bila berkas model tidak ada. joblib berbasis
    pickle: jangan memuat model dari sumber tak tepercaya.
    """
    path = model_path(base_dir)
    if not os.path.isfile(path):
        return None
    verify_model_hash(path)
    import joblib
    return joblib.load(path)


def save_model(model, base_dir=BASE_DIR):
    """Simpan model + sidecar sha256-nya, kembalikan path model."""
    import joblib
    path = model_path(base_dir)
    joblib.dump(model, path)
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    with open(path + ".sha256", "w", encoding="utf-8") as fh:
        fh.write("%s  %s\n" % (digest.hexdigest(), MODEL_FILENAME))
    return path
