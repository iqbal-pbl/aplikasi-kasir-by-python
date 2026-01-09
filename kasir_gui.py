import tkinter as tk
from tkinter import messagebox
import sqlite3

# ================= DATABASE =================
def connect():
    return sqlite3.connect("kasir.db")

def setup_db():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS barang (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT UNIQUE,
        harga INTEGER,
        stok INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS transaksi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        total INTEGER,
        bayar INTEGER,
        kembalian INTEGER,
        waktu TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    barang_awal = [
        ("Telur", 2500, 50),
        ("Tepung", 9000, 40),
        ("Gula", 14000, 30)
    ]

    for b in barang_awal:
        cur.execute("""
        INSERT OR IGNORE INTO barang (nama, harga, stok)
        VALUES (?, ?, ?)
        """, b)

    conn.commit()
    conn.close()

# ================= APLIKASI =================
class KasirApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Kasir Sembako")
        self.cart = []
        self.total = 0

        self.build_ui()
        self.load_barang()

    def build_ui(self):
        tk.Label(self.root, text="SISTEM KASIR SEMBAKO", font=("Arial", 16, "bold")).pack(pady=10)

        self.listbox = tk.Listbox(self.root, width=40)
        self.listbox.pack()

        tk.Label(self.root, text="Qty").pack()
        self.qty_entry = tk.Entry(self.root)
        self.qty_entry.pack()

        tk.Button(self.root, text="Tambah ke Keranjang", command=self.add_cart).pack(pady=5)

        self.total_label = tk.Label(self.root, text="Total: Rp0", font=("Arial", 12))
        self.total_label.pack()

        tk.Label(self.root, text="Bayar").pack()
        self.bayar_entry = tk.Entry(self.root)
        self.bayar_entry.pack()

        tk.Button(self.root, text="Bayar & Cetak Struk", command=self.bayar).pack(pady=10)

    def load_barang(self):
        self.listbox.delete(0, tk.END)
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT nama, harga, stok FROM barang")
        for b in cur.fetchall():
            self.listbox.insert(tk.END, f"{b[0]} | Rp{b[1]} | Stok:{b[2]}")
        conn.close()

    def add_cart(self):
        try:
            idx = self.listbox.curselection()[0]
            qty = int(self.qty_entry.get())
        except:
            messagebox.showerror("Error", "Pilih barang & qty")
            return

        item = self.listbox.get(idx).split(" | ")
        nama = item[0]
        harga = int(item[1].replace("Rp", ""))

        subtotal = harga * qty
        self.total += subtotal
        self.cart.append((nama, qty, subtotal))
        self.total_label.config(text=f"Total: Rp{self.total}")

    def bayar(self):
        try:
            bayar = int(self.bayar_entry.get())
        except:
            messagebox.showerror("Error", "Masukkan jumlah bayar")
            return

        if bayar < self.total:
            messagebox.showerror("Error", "Uang kurang")
            return

        kembali = bayar - self.total

        conn = connect()
        cur = conn.cursor()

        for item in self.cart:
            cur.execute("""
            UPDATE barang SET stok = stok - ?
            WHERE nama = ?
            """, (item[1], item[0]))

        cur.execute("""
        INSERT INTO transaksi (total, bayar, kembalian)
        VALUES (?, ?, ?)
        """, (self.total, bayar, kembali))

        conn.commit()
        conn.close()

        messagebox.showinfo("STRUK",
            f"TOTAL: Rp{self.total}\nBAYAR: Rp{bayar}\nKEMBALI: Rp{kembali}"
        )

        self.cart.clear()
        self.total = 0
        self.total_label.config(text="Total: Rp0")
        self.load_barang()

# ================= MAIN =================
if __name__ == "__main__":
    setup_db()
    root = tk.Tk()
    root.geometry("400x500")
    app = KasirApp(root)
    root.mainloop()