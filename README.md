# skripsi-ade

Klasifikasi citra daun cabai rawit dengan Support Vector Machine (SVM) dan
OpenCV, dibuat untuk keperluan skripsi Ade (2023).

## Status

Arsip skripsi. Kode terakhir diubah pada 2023; audit tata kelola dilakukan
pada 2026. Belum ada rilis dan belum ada jaminan akurasi model untuk pemakaian
di luar konteks skripsi ini.

## Isi repo

- `run.py` — pelatihan SVM dari folder dataset dan prediksi folder uji.
- `test.py` — antarmuka Tkinter klasifikasi gambar unggahan (bukan test otomatis).
- `upload_image.py` — antarmuka Tkinter pratinjau segmentasi citra.
- `folder_matang/`, `folder_muda/`, `folder_busuk/` — dataset gambar latih.
- `folder_test/` — gambar uji tanpa label kebenaran per berkas.
- `svm_model.joblib` — model tersimpan hasil pelatihan lama.
- `requirements.txt` — dependensi Python yang dipin ke versi 2023.

Catatan penting: nama folder dataset dan nama kelas yang ditampilkan program
belum sepenuhnya selaras; lihat issue audit terbuka sebelum menafsirkan hasil
klasifikasi.

## Menjalankan

Siapkan Python dan lingkungan virtual, pasang dependensi dari
`requirements.txt`, lalu jalankan berkas pelatihan atau antarmuka Tkinter dari
folder akar repo. Versi Python yang terverifikasi belum dicatat di repo ini.
Antarmuka membutuhkan Tkinter dari instalasi Python sistem.

## Lisensi

MIT — lihat berkas `LICENSE`. Dataset gambar dan model di repo ini mengikuti
lisensi yang sama kecuali dinyatakan lain oleh pemiliknya.
