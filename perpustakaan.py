import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime

class DatabaseHelper:
    def __init__(self, db_name="perpustakaan.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Tabel Buku
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS buku (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                judul TEXT NOT NULL,
                penulis TEXT NOT NULL,
                status TEXT DEFAULT 'Tersedia'
            )
        ''')
        # Tabel Peminjaman
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS peminjaman (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                buku_id INTEGER,
                peminjam TEXT NOT NULL,
                tanggal_pinjam TEXT NOT NULL,
                FOREIGN KEY(buku_id) REFERENCES buku(id)
            )
        ''')
        self.conn.commit()

    def tambah_buku(self, judul, penulis):
        self.cursor.execute("INSERT INTO buku (judul, penulis) VALUES (?, ?)", (judul, penulis))
        self.conn.commit()

    def ambil_semua_buku(self):
        self.cursor.execute("SELECT * FROM buku")
        return self.cursor.fetchall()

    def pinjam_buku(self, buku_id, peminjam):
        self.cursor.execute("UPDATE buku SET status = 'Dipinjam' WHERE id = ?", (buku_id,))
        tanggal = datetime.date.today().strftime("%Y-%m-%d")
        self.cursor.execute("INSERT INTO peminjaman (buku_id, peminjam, tanggal_pinjam) VALUES (?, ?, ?)", 
                            (buku_id, peminjam, tanggal))
        self.conn.commit()

    def kembalikan_buku(self, buku_id):
        self.cursor.execute("UPDATE buku SET status = 'Tersedia' WHERE id = ?", (buku_id,))
        self.cursor.execute("DELETE FROM peminjaman WHERE buku_id = ?", (buku_id,))
        self.conn.commit()

    def close(self):
        self.conn.close()


class AplikasiPerpustakaan:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Manajemen Perpustakaan")
        self.root.geometry("800x500")
        self.db = DatabaseHelper()

        self.setup_ui()
        self.refresh_tabel()

    def setup_ui(self):
        # Frame Input
        frame_input = tk.LabelFrame(self.root, text="Kelola Buku & Peminjaman", padx=10, pady=10)
        frame_input.pack(fill="x", padx=10, pady=10)

        # Input Buku Baru
        tk.Label(frame_input, text="Judul Buku:").grid(row=0, column=0, sticky="w")
        self.entry_judul = tk.Entry(frame_input, width=30)
        self.entry_judul.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_input, text="Penulis:").grid(row=1, column=0, sticky="w")
        self.entry_penulis = tk.Entry(frame_input, width=30)
        self.entry_penulis.grid(row=1, column=1, padx=5, pady=5)

        tk.Button(frame_input, text="Tambah Buku", command=self.tambah_buku_ui, bg="#4CAF50", fg="white").grid(row=0, column=2, rowspan=2, padx=10, sticky="nsew")

        # Separator
        ttk.Separator(frame_input, orient='vertical').grid(row=0, column=3, rowspan=2, sticky='ns', padx=10)

        # Input Peminjaman
        tk.Label(frame_input, text="Nama Peminjam:").grid(row=0, column=4, sticky="w")
        self.entry_peminjam = tk.Entry(frame_input, width=30)
        self.entry_peminjam.grid(row=0, column=5, padx=5, pady=5)

        tk.Button(frame_input, text="Pinjam Buku Terpilih", command=self.pinjam_buku_ui, bg="#2196F3", fg="white").grid(row=1, column=4, padx=5, pady=5, sticky="we")
        tk.Button(frame_input, text="Kembalikan Buku", command=self.kembalikan_buku_ui, bg="#f44336", fg="white").grid(row=1, column=5, padx=5, pady=5, sticky="we")

        # Frame Tabel
        frame_tabel = tk.Frame(self.root, padx=10, pady=10)
        frame_tabel.pack(fill="both", expand=True)

        kolom = ("ID", "Judul Buku", "Penulis", "Status")
        self.tree = ttk.Treeview(frame_tabel, columns=kolom, show="headings")
        
        for col in kolom:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150 if col != "ID" else 50, anchor="center")
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        scrollbar = ttk.Scrollbar(frame_tabel, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def refresh_tabel(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        buku_list = self.db.ambil_semua_buku()
        for buku in buku_list:
            self.tree.insert("", "end", values=buku)

    def tambah_buku_ui(self):
        judul = self.entry_judul.get()
        penulis = self.entry_penulis.get()
        if judul and penulis:
            self.db.tambah_buku(judul, penulis)
            self.refresh_tabel()
            self.entry_judul.delete(0, tk.END)
            self.entry_penulis.delete(0, tk.END)
            messagebox.showinfo("Sukses", "Buku berhasil ditambahkan!")
        else:
            messagebox.showwarning("Peringatan", "Judul dan Penulis tidak boleh kosong!")

    def pinjam_buku_ui(self):
        selected = self.tree.selection()
        peminjam = self.entry_peminjam.get()

        if not selected:
            messagebox.showwarning("Peringatan", "Pilih buku dari tabel terlebih dahulu!")
            return
        if not peminjam:
            messagebox.showwarning("Peringatan", "Nama peminjam tidak boleh kosong!")
            return

        item = self.tree.item(selected[0])
        buku_id = item['values'][0]
        status = item['values'][3]

        if status == 'Dipinjam':
            messagebox.showerror("Error", "Buku ini sedang dipinjam!")
            return

        self.db.pinjam_buku(buku_id, peminjam)
        self.refresh_tabel()
        self.entry_peminjam.delete(0, tk.END)
        messagebox.showinfo("Sukses", f"Buku berhasil dipinjam oleh {peminjam}.")

    def kembalikan_buku_ui(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih buku dari tabel terlebih dahulu!")
            return

        item = self.tree.item(selected[0])
        buku_id = item['values'][0]
        status = item['values'][3]

        if status == 'Tersedia':
            messagebox.showinfo("Info", "Buku ini sudah berstatus Tersedia di perpustakaan.")
            return

        self.db.kembalikan_buku(buku_id)
        self.refresh_tabel()
        messagebox.showinfo("Sukses", "Buku berhasil dikembalikan!")


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiPerpustakaan(root)
    root.mainloop()