"""Antarmuka Tkinter klasifikasi daun cabai rawit (dulu test.py).

Nama diganti agar tidak tertangkap discovery pytest (issue #10).
Mengimpor modul ini tidak membuka jendela dan tidak melatih model;
GUI hanya berjalan lewat main() (issue #3, #18 pola yang sama).
"""
import os
import tkinter as tk
from tkinter import filedialog, messagebox

import klasifikasi

UKURAN_HALAMAN_GALERI = 24
FILETYPES = [("Berkas gambar", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
             ("Semua berkas", "*.*")]


def muat_model():
    """Model tersimpan terverifikasi hash; bila tidak ada, latih baru.

    Mengembalikan (model, keterangan_sumber). Model lama era
    scikit-learn 1.3.1 mungkin tidak termuat di versi baru; kegagalan
    itu dilaporkan, bukan ditelan diam-diam.
    """
    try:
        model = klasifikasi.load_saved_model()
    except Exception as exc:  # hash tidak cocok / pickle tak kompatibel
        return None, "Model tersimpan tidak bisa dimuat: %s" % exc
    if model is not None:
        return model, "Model tersimpan svm_model.joblib (hash terverifikasi)."
    return None, "Model tersimpan tidak ada; latih dulu dengan run.py."


class AplikasiKlasifikasi:
    def __init__(self, root, model=None, keterangan_model=""):
        self.root = root
        self.model = model
        self.gambar_unggahan = None  # segmentasi 2D, None = belum memilih
        self.galeri_paths = []
        self.galeri_judul = ""
        self.halaman = 0
        self._foto_galeri = []

        root.title("Klasifikasi Daun Cabai Rawit")
        root.minsize(640, 480)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        bar_tombol = tk.Frame(root)
        bar_tombol.grid(row=0, column=0, sticky="ew")
        for kolom, (label, _folder, nama) in enumerate(klasifikasi.KELAS):
            tk.Button(bar_tombol, text="Tampilkan " + nama.rsplit(" ", 1)[-1],
                      command=lambda l=label: self.tampilkan_galeri(l)
                      ).grid(row=0, column=kolom, sticky="ew")
            bar_tombol.columnconfigure(kolom, weight=1)
        tk.Button(bar_tombol, text="Unggah Gambar",
                  command=self.klasifikasi_unggahan).grid(row=1, column=0,
                                                          sticky="ew")

        self.label_model = tk.Label(root, text=keterangan_model,
                                    anchor="w", wraplength=620)
        self.label_model.grid(row=1, column=0, sticky="ew")

        # Galeri dengan scrollbar; isi dibersihkan sebelum diisi ulang
        # dan dibatasi per halaman (issue #16).
        wadah = tk.Frame(root)
        wadah.grid(row=2, column=0, sticky="nsew")
        wadah.columnconfigure(0, weight=1)
        wadah.rowconfigure(0, weight=1)
        self.kanvas = tk.Canvas(wadah)
        self.kanvas.grid(row=0, column=0, sticky="nsew")
        gulir = tk.Scrollbar(wadah, orient="vertical",
                             command=self.kanvas.yview)
        gulir.grid(row=0, column=1, sticky="ns")
        self.kanvas.configure(yscrollcommand=gulir.set)
        self.frame_galeri = tk.Frame(self.kanvas)
        self.kanvas.create_window((0, 0), window=self.frame_galeri,
                                  anchor="nw")
        self.frame_galeri.bind(
            "<Configure>",
            lambda _e: self.kanvas.configure(
                scrollregion=self.kanvas.bbox("all")))

        bar_halaman = tk.Frame(root)
        bar_halaman.grid(row=3, column=0, sticky="ew")
        self.tombol_sebelum = tk.Button(bar_halaman, text="Sebelumnya",
                                        command=self.halaman_sebelum,
                                        state="disabled")
        self.tombol_sebelum.grid(row=0, column=0)
        self.label_halaman = tk.Label(bar_halaman, text="")
        self.label_halaman.grid(row=0, column=1)
        self.tombol_berikut = tk.Button(bar_halaman, text="Berikutnya",
                                        command=self.halaman_berikut,
                                        state="disabled")
        self.tombol_berikut.grid(row=0, column=2)

        self.label_gambar = tk.Label(root)
        self.label_gambar.grid(row=4, column=0)
        self.label_hasil = tk.Label(root, text="Hasil klasifikasi: -",
                                    wraplength=620)
        self.label_hasil.grid(row=5, column=0, sticky="ew")
        self.label_berkas = tk.Label(root, text="Berkas: -", wraplength=620)
        self.label_berkas.grid(row=6, column=0, sticky="ew")

    # -- galeri ------------------------------------------------------
    def tampilkan_galeri(self, label):
        folder = klasifikasi.folder_kelas(label)
        self.galeri_paths = klasifikasi.iter_image_paths(folder)
        self.galeri_judul = klasifikasi.nama_kelas(label)
        self.halaman = 0
        self._render_halaman()

    def _jumlah_halaman(self):
        return max(1, -(-len(self.galeri_paths) // UKURAN_HALAMAN_GALERI))

    def halaman_sebelum(self):
        if self.halaman > 0:
            self.halaman -= 1
            self._render_halaman()

    def halaman_berikut(self):
        if self.halaman < self._jumlah_halaman() - 1:
            self.halaman += 1
            self._render_halaman()

    def _render_halaman(self):
        from PIL import Image, ImageTk

        for widget in self.frame_galeri.winfo_children():
            widget.destroy()
        self._foto_galeri = []
        awal = self.halaman * UKURAN_HALAMAN_GALERI
        potongan = self.galeri_paths[awal:awal + UKURAN_HALAMAN_GALERI]
        for i, path in enumerate(potongan):
            segmented = klasifikasi.load_image_file(path)
            baris, kolom = divmod(i, 4)
            sel = tk.Frame(self.frame_galeri)
            sel.grid(row=baris, column=kolom, padx=4, pady=4)
            if segmented is None:
                tk.Label(sel, text="(tidak terbaca)").pack()
            else:
                foto = ImageTk.PhotoImage(
                    Image.fromarray(segmented).resize((96, 96)))
                self._foto_galeri.append(foto)
                tk.Label(sel, image=foto).pack()
            tk.Label(sel, text=os.path.basename(path),
                     wraplength=110).pack()
        total = self._jumlah_halaman()
        self.label_halaman.config(
            text="%s — halaman %d/%d (%d gambar)" % (
                self.galeri_judul, self.halaman + 1, total,
                len(self.galeri_paths)) if self.galeri_paths else "")
        self.tombol_sebelum.config(
            state="normal" if self.halaman > 0 else "disabled")
        self.tombol_berikut.config(
            state="normal" if self.halaman < total - 1 else "disabled")
        self.kanvas.yview_moveto(0)

    # -- klasifikasi unggahan ----------------------------------------
    def klasifikasi_unggahan(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES)
        if not path:
            return  # dialog dibatalkan: bukan error (issue #5)
        segmented = klasifikasi.load_image_file(path)
        if segmented is None:
            messagebox.showerror(
                "Gambar tidak terbaca",
                "Berkas itu bukan gambar yang bisa dibaca: %s" % path)
            return
        self.gambar_unggahan = segmented
        self._tampilkan_gambar(segmented)
        self.label_berkas.config(text="Berkas: %s" % path)
        if self.model is None:
            self.label_hasil.config(
                text="Hasil klasifikasi: model belum tersedia "
                     "(latih dulu dengan run.py).")
            return
        import numpy as np

        features = np.array(segmented).reshape(1, -1)
        label, margin, yakin = klasifikasi.predict_with_margin(
            self.model, features)
        teks = "Hasil klasifikasi: %s" % klasifikasi.nama_kelas(int(label))
        if margin is not None:
            teks += " (margin keputusan %.3f)" % margin
        if not yakin:
            teks += (" — TIDAK YAKIN: margin rendah, foto mungkin di luar "
                     "cakupan tiga kelas daun cabai rawit.")
        self.label_hasil.config(text=teks)

    def _tampilkan_gambar(self, segmented_2d):
        from PIL import Image, ImageTk

        foto = ImageTk.PhotoImage(
            Image.fromarray(segmented_2d).resize((200, 200)))
        self.label_gambar.config(image=foto)
        self.label_gambar.image = foto


def main():
    model, keterangan = muat_model()
    root = tk.Tk()
    AplikasiKlasifikasi(root, model=model, keterangan_model=keterangan)
    root.mainloop()


if __name__ == "__main__":
    main()
