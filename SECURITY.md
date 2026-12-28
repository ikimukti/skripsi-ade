# Keamanan

Laporkan dugaan kerentanan lewat issue tanpa menyertakan nilai secret/token
atau data pribadi; sebutkan berkas/baris dan jenis masalahnya saja.

Catatan khusus repo ini: berkas model `.joblib` berbasis pickle. Memuat model
dari sumber tidak tepercaya dapat menjalankan kode arbitrer. Hanya muat model
yang asal dan integritasnya (mis. hash SHA-256) terverifikasi.
