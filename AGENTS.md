# AGENTS.md

Panduan untuk agen dan kontributor di repo skripsi-ade.

## Konteks

- Klasifikasi citra daun cabai rawit dengan SVM (scikit-learn) dan OpenCV.
- Berkas utama: `klasifikasi.py` (pemetaan kelas + preprocessing bersama),
  `run.py` (pelatihan), `gui_klasifikasi.py` dan `upload_image.py` (GUI Tkinter).
- Dataset gambar besar ada di `folder_matang/`, `folder_muda/`, `folder_busuk/`,
  `folder_test/`; jangan menambah gambar mentah baru ke Git tanpa keputusan pemilik.
- Model `svm_model.joblib` adalah artefak pickle/joblib: jangan memuat model dari
  sumber tidak tepercaya.

## Aturan kerja

- Jangan menjalankan pelatihan penuh atau GUI hanya untuk memeriksa perubahan
  dokumentasi; audit statis dan pemeriksa repo cukup.
- Setiap temuan issue wajib menyertakan bukti: path berkas dan nomor baris,
  output perintah, atau hash commit. Klaim tanpa bukti labeli "kandidat".
- Jangan menulis nilai secret/token ke issue, commit, atau log.
- Perubahan makna label kelas, penghapusan dataset, penulisan ulang riwayat Git,
  dan penggantian lisensi adalah keputusan pemilik repo.
- Samakan nama folder, label kelas, dan parameter preprocessing di semua berkas
  bila mengubah salah satunya.

## Pemeriksaan

- Pemeriksa tata kelola: `scripts/check-repo.py` (hanya memeriksa keberadaan
  berkas wajib dan pola dasar, tidak menjalankan kode aplikasi).
- Test otomatis logika: `python3 -m unittest discover -s tests -v`
  (stdlib, stub cv2, tanpa dataset/GUI); CI Woodpecker menjalankannya.
