"""Pelatihan SVM klasifikasi daun cabai rawit.

Mengimpor modul ini TIDAK melatih model (issue #3); pelatihan hanya
berjalan lewat main() / `python3 run.py`. Pemetaan kelas dan
preprocessing bersama ada di klasifikasi.py.
"""
import os

import klasifikasi


def train_and_evaluate(base_dir=klasifikasi.BASE_DIR):
    """Latih SVM, laporkan akurasi + metrik per kelas (issue #10, #17).

    Pembagian latih/validasi berstratifikasi dengan random_state tetap.
    Mengembalikan (model, accuracy).
    """
    import numpy as np
    from sklearn import svm
    from sklearn.metrics import accuracy_score, classification_report
    from sklearn.metrics import confusion_matrix
    from sklearn.model_selection import train_test_split

    data = klasifikasi.load_dataset(base_dir)
    for path in data["skipped"]:
        print("Dilewati (tidak terbaca):", path)
    if not data["images"]:
        raise SystemExit("Tidak ada gambar latih terbaca di folder kelas.")
    X = np.array(data["images"]).reshape(len(data["images"]), -1)
    y = np.array(data["labels"])
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    model = svm.SVC(kernel="linear", C=1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    labels = [label for label, _f, _n in klasifikasi.KELAS]
    print("Accuracy:", accuracy)
    print("Confusion matrix (baris=aktual, kolom=prediksi, urutan label",
          labels, "):")
    print(confusion_matrix(y_test, y_pred, labels=labels))
    print(classification_report(
        y_test, y_pred,
        target_names=[nama for _l, _f, nama in klasifikasi.KELAS],
        zero_division=0))
    return model, accuracy


def predict_test_folder(model, base_dir=klasifikasi.BASE_DIR):
    """Prediksi folder_test sebagai pasangan nama berkas -> kelas (#4)."""
    import numpy as np

    folder = os.path.join(base_dir, klasifikasi.FOLDER_UJI)
    images, _labels, paths, skipped = klasifikasi.load_images(folder, 0)
    for path in skipped:
        print("Dilewati (tidak terbaca):", path)
    results = []
    if images:
        X = np.array(images).reshape(len(images), -1)
        for path, label in zip(paths, model.predict(X)):
            results.append((os.path.basename(path), int(label),
                            klasifikasi.nama_kelas(int(label))))
    for name, _label, class_name in results:
        print(name, "->", class_name)
    return results


def main():
    model, accuracy = train_and_evaluate()
    if accuracy > 0.7:
        path = klasifikasi.save_model(model)
        print("Model SVM disimpan sebagai", path, "(+ sidecar .sha256)")
    else:
        # Jangan diam-diam memakai model lama untuk prediksi (issue #3).
        print("PERINGATAN: akurasi %.3f tidak melewati 0,7; model baru "
              "TIDAK disimpan dan prediksi di bawah memakai model baru "
              "ini, bukan model lama di disk." % accuracy)
    predict_test_folder(model)


if __name__ == "__main__":
    main()
