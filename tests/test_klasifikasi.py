"""Test logika klasifikasi tanpa dataset, GUI, cv2, atau sklearn asli.

Jalankan: python3 -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import klasifikasi


class FakeImage:
    def __init__(self, shape=(10, 20)):
        self.shape = shape


class FakeCv2:
    IMREAD_GRAYSCALE = 0
    ADAPTIVE_THRESH_MEAN_C = 0
    ADAPTIVE_THRESH_GAUSSIAN_C = 1
    THRESH_BINARY = 0
    BORDER_CONSTANT = 0

    def __init__(self):
        self.threshold_method = None
        self.resized_to = None

    def imread(self, path, _flags):
        if "rusak" in os.path.basename(path):
            return None
        return FakeImage()

    def resize(self, image, size):
        self.resized_to = size
        return FakeImage(shape=(size[1], size[0]))

    def copyMakeBorder(self, image, top, bottom, left, right, _type,
                       value=None):
        return FakeImage(shape=(image.shape[0] + top + bottom,
                                image.shape[1] + left + right))

    def adaptiveThreshold(self, image, _max, method, _type, _block, _c):
        self.threshold_method = method
        return image


class TestTaksonomi(unittest.TestCase):
    def test_kelas_kanonis_sesuai_folder_nyata(self):
        self.assertEqual(
            [(label, folder) for label, folder, _n in klasifikasi.KELAS],
            [(0, "folder_matang"), (1, "folder_muda"), (2, "folder_busuk")])
        self.assertIn("Matang", klasifikasi.nama_kelas(0))
        self.assertIn("Muda", klasifikasi.nama_kelas(1))
        self.assertIn("Busuk", klasifikasi.nama_kelas(2))
        self.assertEqual(klasifikasi.nama_kelas(99),
                         "Kelas tidak dikenali")


class TestLoadImages(unittest.TestCase):
    def test_terurut_filter_dan_lewati_rusak(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("b.jpg", "a.png", "catatan.txt", "rusak.jpg"):
                open(os.path.join(tmp, name), "wb").close()
            os.mkdir(os.path.join(tmp, "subfolder.jpg"))
            images, labels, paths, skipped = klasifikasi.load_images(
                tmp, 2, cv2_module=FakeCv2())
        self.assertEqual([os.path.basename(p) for p in paths],
                         ["a.png", "b.jpg"])
        self.assertEqual(labels, [2, 2])
        self.assertEqual(len(images), 2)
        self.assertEqual([os.path.basename(p) for p in skipped],
                         ["rusak.jpg"])


class TestPreprocess(unittest.TestCase):
    def test_threshold_mean_bukan_gaussian(self):
        fake = FakeCv2()
        klasifikasi.preprocess_image(FakeImage(), cv2_module=fake)
        self.assertEqual(fake.threshold_method,
                         FakeCv2.ADAPTIVE_THRESH_MEAN_C)
        self.assertEqual(fake.resized_to, (128, 128))

    def test_none_ditolak(self):
        with self.assertRaises(ValueError):
            klasifikasi.preprocess_image(None, cv2_module=FakeCv2())

    def test_letterbox_mempertahankan_aspek(self):
        # 200x100 ke 128x128: lebar penuh, tinggi 64, pad vertikal 32.
        self.assertEqual(klasifikasi.letterbox_geometry(200, 100),
                         (128, 64, 0, 32))
        fake = FakeCv2()
        hasil = klasifikasi.preprocess_image(
            FakeImage(shape=(100, 200)), cv2_module=fake, letterbox=True)
        self.assertEqual(hasil.shape, (128, 128))


class FakeModel:
    classes_ = [0, 1, 2]

    def __init__(self, scores):
        self._scores = scores

    def predict(self, _features):
        return [self.classes_[self._scores.index(max(self._scores))]]

    def decision_function(self, _features):
        return [self._scores]


class TestMargin(unittest.TestCase):
    def test_margin_besar_yakin(self):
        label, margin, yakin = klasifikasi.predict_with_margin(
            FakeModel([2.0, 0.5, -1.0]), [[0]])
        self.assertEqual(label, 0)
        self.assertAlmostEqual(margin, 1.5)
        self.assertTrue(yakin)

    def test_margin_kecil_tidak_yakin(self):
        label, margin, yakin = klasifikasi.predict_with_margin(
            FakeModel([0.51, 0.50, -1.0]), [[0]])
        self.assertEqual(label, 0)
        self.assertFalse(yakin)

    def test_tanpa_decision_function(self):
        class Polos:
            def predict(self, _f):
                return [1]
        self.assertEqual(
            klasifikasi.predict_with_margin(Polos(), [[0]]),
            (1, None, False))


class TestHashModel(unittest.TestCase):
    def test_verify_hash(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "model.joblib")
            with open(path, "wb") as fh:
                fh.write(b"isi-model")
            digest = hashlib.sha256(b"isi-model").hexdigest()
            with open(path + ".sha256", "w") as fh:
                fh.write("%s  model.joblib\n" % digest)
            self.assertTrue(klasifikasi.verify_model_hash(path))
            with open(path, "ab") as fh:
                fh.write(b"diubah")
            with self.assertRaises(ValueError):
                klasifikasi.verify_model_hash(path)


if __name__ == "__main__":
    unittest.main()
