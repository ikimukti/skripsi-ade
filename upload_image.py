"""Pratinjau segmentasi citra (Tkinter).

Mengimpor modul ini tidak membuka jendela (issue #18); GUI hanya
berjalan lewat main(). Segmentasi memakai preprocessing bersama yang
sama persis dengan pelatihan (threshold adaptif MEAN, issue #6) dan
hasil segmentasi benar-benar ditampilkan.
"""
import os
import tkinter as tk
from tkinter import filedialog, messagebox

import klasifikasi

FILETYPES = [("Berkas gambar", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
             ("Semua berkas", "*.*")]
DEFAULT_IMAGE = os.path.join(klasifikasi.BASE_DIR, "default_image.png")


class AplikasiSegmentasi:
    def __init__(self, root):
        self.root = root
        self.image_path = None
        root.title("Aplikasi Segmentasi Citra")
        root.minsize(480, 420)
        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        tk.Label(root, text="Aplikasi Segmentasi Citra",
                 font=("Helvetica", 16)).grid(row=0, column=0, columnspan=2)

        self.label_asli = tk.Label(root)
        self.label_asli.grid(row=1, column=0, sticky="nsew")
        self.label_segmentasi = tk.Label(root)
        self.label_segmentasi.grid(row=1, column=1, sticky="nsew")
        tk.Label(root, text="Gambar Asli",
                 font=("Helvetica", 12)).grid(row=2, column=0)
        tk.Label(root, text="Segmentasi Citra",
                 font=("Helvetica", 12)).grid(row=2, column=1)
        self._placeholder(self.label_asli)
        self._placeholder(self.label_segmentasi)

        bar = tk.Frame(root)
        bar.grid(row=3, column=0, columnspan=2)
        tk.Button(bar, text="Unggah Gambar",
                  command=self.browse_image).grid(row=0, column=0)
        self.tombol_segmentasi = tk.Button(
            bar, text="Segmentasi", command=self.segment_image,
            state="disabled")
        self.tombol_segmentasi.grid(row=0, column=1)

    def _placeholder(self, label):
        from PIL import Image, ImageTk

        if os.path.isfile(DEFAULT_IMAGE):
            gambar = Image.open(DEFAULT_IMAGE).resize((200, 200))
        else:
            gambar = Image.new("RGB", (200, 200), "white")
        foto = ImageTk.PhotoImage(gambar)
        label.config(image=foto)
        label.image = foto

    def browse_image(self):
        path = filedialog.askopenfilename(filetypes=FILETYPES)
        if not path:
            return  # dibatalkan: state lama tidak berubah (issue #5)
        from PIL import Image, ImageTk

        try:
            with Image.open(path) as gambar:
                gambar.verify()
            foto = ImageTk.PhotoImage(
                Image.open(path).resize((200, 200)))
        except Exception:
            messagebox.showerror(
                "Gambar tidak terbaca",
                "Berkas itu bukan gambar yang bisa dibaca: %s" % path)
            return
        self.image_path = path
        self.label_asli.config(image=foto)
        self.label_asli.image = foto
        self._placeholder(self.label_segmentasi)
        self.tombol_segmentasi.config(state="normal")

    def segment_image(self):
        if not self.image_path:
            return
        segmented = klasifikasi.load_image_file(self.image_path)
        if segmented is None:
            messagebox.showerror(
                "Gambar tidak terbaca",
                "Berkas itu bukan gambar yang bisa dibaca: %s"
                % self.image_path)
            return
        from PIL import Image, ImageTk

        foto = ImageTk.PhotoImage(
            Image.fromarray(segmented).resize((200, 200)))
        self.label_segmentasi.config(image=foto)
        self.label_segmentasi.image = foto


def main():
    root = tk.Tk()
    AplikasiSegmentasi(root)
    root.mainloop()


if __name__ == "__main__":
    main()
