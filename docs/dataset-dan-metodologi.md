# Dataset, model besar, dan metodologi — catatan keputusan

## Ukuran di Git (issue #8)

Fakta audit 2026-12-28: tree repo 315 blob, total 968.375.758 byte;
306 berkas JPG dataset (`folder_matang` 95, `folder_muda` 91,
`folder_busuk` 93, `folder_test` 27); model `svm_model.joblib`
28.714.339 byte; ukuran repo menurut GitHub ±918 MB. Clone penuh berat.

Keputusan pemilik yang masih menunggu (tidak dikerjakan sepihak):
pindahkan dataset/model ke Git LFS, GitHub Release, atau penyimpanan
dataset eksternal dengan checksum + petunjuk unduh; dokumentasikan
sumber/izin dataset; periksa metadata EXIF (lokasi/perangkat) sebelum
publikasi lebih luas. Penulisan ulang riwayat Git untuk mengecilkan
repo juga keputusan pemilik. Sampai keputusan itu ada, jangan menambah
gambar mentah baru ke Git (lihat AGENTS.md), dan gunakan sparse-checkout
bila hanya bekerja pada kode:

```sh
git clone --filter=blob:none --sparse <url-repo>
git sparse-checkout set '/*' '!/folder_*' '!*.jpg'
```

## Metodologi preprocessing (issue #15, kandidat)

Preprocessing saat ini: grayscale -> resize paksa 128x128 -> adaptive
threshold MEAN biner -> 16.384 fitur piksel mentah dari 279 sampel,
tanpa normalisasi 0/255 sebelum SVM linear. Warna dan gradasi dibuang
padahal kelas matang/muda/busuk masuk akal berkaitan dengan warna.

Yang sudah disiapkan di kode: `klasifikasi.preprocess_image(...,
letterbox=True)` mempertahankan aspek rasio (dengan test geometri),
tetapi bawaan tetap resize paksa agar cocok dengan model tersimpan
lama. Mengganti preprocessing bawaan tanpa ablation akan membakukan
pilihan yang belum terbukti dan membuat model lama tak sebanding.

Rencana ablation yang diusulkan (keputusan + eksekusi pemilik):
bandingkan tercatat dengan validasi yang sama — (a) grayscale biner
saat ini, (b) letterbox + normalisasi 0..1, (c) histogram warna
HSV/Lab, (d) HOG, (e) gabungan — lalu pilih berdasar metrik per kelas
yang dicetak `run.py`, dan catat hasilnya di README. Pembagian
validasi saat ini berstratifikasi (`random_state=42`); pengelompokan
menurut sesi pengambilan (burst) belum dilakukan karena label sesi
tidak tercatat (terkait issue #10).
