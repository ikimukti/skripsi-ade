# skripsi-ade

Klasifikasi citra daun cabai rawit dengan Support Vector Machine (SVM) dan
OpenCV, dibuat untuk keperluan skripsi Ade (2023).

## Status

Arsip skripsi. Kode terakhir diubah pada 2023; audit tata kelola dilakukan
pada 2026. Belum ada rilis dan belum ada jaminan akurasi model untuk pemakaian
di luar konteks skripsi ini.

## Isi repo

- `klasifikasi.py` — pemetaan kelas + preprocessing bersama (satu sumber
  kebenaran untuk pelatihan, GUI, dan pratinjau).
- `run.py` — pelatihan SVM dari folder dataset dan prediksi folder uji.
- `gui_klasifikasi.py` — antarmuka Tkinter klasifikasi gambar unggahan
  (dulu `test.py`; diganti nama agar tidak tertangkap discovery pytest).
- `upload_image.py` — antarmuka Tkinter pratinjau segmentasi citra.
- `tests/test_klasifikasi.py` — test otomatis logika (stdlib unittest,
  tanpa dataset/GUI): `python3 -m unittest discover -s tests -v`.
- `folder_matang/`, `folder_muda/`, `folder_busuk/` — dataset gambar latih.
- `folder_test/` — gambar uji tanpa label kebenaran per berkas.
- `svm_model.joblib` — model tersimpan hasil pelatihan lama.
- `requirements.txt` — dependensi Python tumpukan ML (numpy, scipy,
  scikit-learn, OpenCV, joblib, threadpoolctl, Pillow) yang dinaikkan
  terkoordinasi; terverifikasi di Python 3.12.

Taksonomi kelas kanonis (issue #2): `folder_matang` = label 0 "Daun Cabai
Rawit Matang", `folder_muda` = label 1 "Daun Cabai Rawit Muda",
`folder_busuk` = label 2 "Daun Cabai Rawit Busuk", didefinisikan satu kali
di `klasifikasi.py`. Nama tampil lama "Sehat/Kering" sudah tidak dipakai
karena tidak cocok dengan folder/label pelatihan.

## Menjalankan

Versi Python terverifikasi: 3.12. Langkah persis (Linux/macOS):

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 run.py               # latih + evaluasi + prediksi folder_test
python3 gui_klasifikasi.py   # GUI klasifikasi gambar unggahan
python3 upload_image.py      # GUI pratinjau segmentasi
```

Windows: `py -3.12 -m venv .venv`, lalu `.venv\Scripts\activate`, sisanya
sama dengan `python` sebagai pengganti `python3`.

Tkinter berasal dari instalasi Python sistem (bukan pip): di Debian/Ubuntu
pasang paket `python3-tk`; di Windows/macOS gunakan installer python.org
yang menyertakan Tcl/Tk.

Syarat foto unggahan yang masuk akal untuk model ini: satu daun cabai rawit
mengisi sebagian besar bingkai, latar polos kontras, cahaya merata tanpa
bayangan keras, format JPG/PNG. Foto di luar cakupan tiga kelas
(matang/muda/busuk) tetap dipaksa masuk salah satu kelas; GUI menandai
"TIDAK YAKIN" bila margin keputusan SVM rendah — tanda itu heuristik,
bukan probabilitas terkalibrasi. Akurasi tidak dijamin di luar konteks
skripsi; angka validasi + confusion matrix dicetak `run.py` tiap pelatihan.

Dataset/model besar dan rencana ablation metodologi: lihat
`docs/dataset-dan-metodologi.md`.

## Nasib model `svm_model.joblib`

Model tersimpan adalah artefak historis era scikit-learn 1.3.1 (2023).
Upgrade tumpukan ML ke scikit-learn 1.10.0 **tidak** memuat ulang dan
**tidak** meregenerasi model ini: berkas joblib adalah pickle (lihat issue
#7). Label kelas kini sudah selaras (issue #2), tetapi latih ulang tetap
keputusan pemilik karena mengubah artefak skripsi. Prediksi model lama di
scikit-learn 1.10.0 tidak dijamin termuat atau sama hasilnya. Sebelum model
dipakai lagi: latih ulang dengan label kanonis, atau uji muat di
lingkungan terisolasi sambil membandingkan prediksi terhadap model hasil
latih ulang.

## Lisensi

MIT — lihat berkas `LICENSE`. Dataset gambar dan model di repo ini mengikuti
lisensi yang sama kecuali dinyatakan lain oleh pemiliknya.
