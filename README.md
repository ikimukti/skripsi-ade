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
- `requirements.txt` — dependensi Python tumpukan ML (numpy, scipy,
  scikit-learn, OpenCV, joblib, threadpoolctl, Pillow) yang dinaikkan
  terkoordinasi; terverifikasi di Python 3.12.

Catatan penting: nama folder dataset dan nama kelas yang ditampilkan program
belum sepenuhnya selaras; lihat issue audit terbuka sebelum menafsirkan hasil
klasifikasi.

## Menjalankan

Siapkan Python dan lingkungan virtual, pasang dependensi dari
`requirements.txt`, lalu jalankan berkas pelatihan atau antarmuka Tkinter dari
folder akar repo. Versi Python yang terverifikasi: 3.12 (instalasi bersih dari
`requirements.txt` + smoke sintetis OpenCV/SVC/Pillow, 2026-12-31).
Antarmuka membutuhkan Tkinter dari instalasi Python sistem.

## Nasib model `svm_model.joblib`

Model tersimpan adalah artefak historis era scikit-learn 1.3.1 (2023).
Upgrade tumpukan ML ke scikit-learn 1.10.0 **tidak** memuat ulang dan
**tidak** meregenerasi model ini: berkas joblib adalah pickle (lihat issue
#7), dan nama folder/label kelas belum selaras (issue #2), jadi latih ulang
sekarang berisiko membakukan label yang salah. Prediksi model lama di
scikit-learn 1.10.0 tidak dijamin termuat atau sama hasilnya. Sebelum model
dipakai lagi: perbaiki label dulu lalu latih ulang, atau uji muat di
lingkungan terisolasi sambil membandingkan prediksi terhadap model hasil
latih ulang.

## Lisensi

MIT — lihat berkas `LICENSE`. Dataset gambar dan model di repo ini mengikuti
lisensi yang sama kecuali dinyatakan lain oleh pemiliknya.
