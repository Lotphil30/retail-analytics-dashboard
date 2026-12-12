import os
import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk, messagebox

FILE_SUMBER = "sales_data.csv"
FILE_LAPORAN = "laporan_analisis_penjualan.csv"
BATAS_STOK_KRITIS = 5

def format_rupiah(angka):
    return f"Rp {int(angka):,}".replace(",", ".")

def muat_dan_analisis_data(nama_file):
    if not os.path.exists(nama_file):
        raise FileNotFoundError(f"File '{nama_file}' tidak ditemukan!")
    df = pd.read_csv(nama_file)
    df["total_pendapatan"] = df["harga_jual"] * df["terjual"]
    df["total_modal"] = df["harga_modal"] * df["terjual"]
    df["laba_bersih"] = df["total_pendapatan"] - df["total_modal"]
    df["margin_persen"] = ((df["laba_bersih"] / df["total_pendapatan"]) * 100).round(1)
    df["status_stok"] = df["sisa_stok"].apply(
        lambda s: "KRITIS - RESTOCK" if s <= BATAS_STOK_KRITIS else "AMAN"
    )
    ringkasan = {
        "total_produk": len(df),
        "total_unit": int(df["terjual"].sum()),
        "total_omzet": int(df["total_pendapatan"].sum()),
        "total_laba": int(df["laba_bersih"].sum()),
        "rata_margin": round(float(df["margin_persen"].mean()), 1),
        "terlaris": df.loc[df["terjual"].idxmax(), "nama_produk"],
        "laba_tertinggi": df.loc[df["laba_bersih"].idxmax(), "nama_produk"],
        "jumlah_kritis": int((df["sisa_stok"] <= BATAS_STOK_KRITIS).sum()),
    }
    return df, ringkasan

def tampilkan_grafik_analisis(df):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))
    fig.canvas.manager.set_window_title("Visualisasi Analisis Penjualan Toko")

    # Grafik 1: Top 8 Produk Laba Bersih Tertinggi
    top_laba = df.sort_values(by="laba_bersih", ascending=True).tail(8)
    laba_juta = top_laba["laba_bersih"] / 1_000_000
    bars = ax1.barh(top_laba["nama_produk"], laba_juta, color="#0284c7", edgecolor="#0f172a")
    ax1.set_title("Top 8 Laba Bersih Produk (Juta Rp)", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Laba Bersih (Juta Rupiah)", fontsize=9)
    ax1.grid(axis="x", linestyle="--", alpha=0.5)
    for bar in bars:
        w = bar.get_width()
        ax1.text(w + 0.15, bar.get_y() + bar.get_height() / 2, f"Rp {w:.2f} jt", va="center", fontsize=8)
    ax1.set_xlim(0, laba_juta.max() * 1.24)

    # Grafik 2: Proporsi Omzet per Kategori
    omzet_kat = df.groupby("kategori")["total_pendapatan"].sum()
    ax2.pie(omzet_kat, labels=omzet_kat.index, autopct="%1.1f%%", startangle=140,
            colors=["#0f172a", "#0284c7", "#10b981", "#f59e0b", "#6366f1"],
            wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax2.set_title("Proporsi Omzet per Kategori", fontsize=10.5, fontweight="bold")
    plt.tight_layout()
    plt.show()
class AplikasiRetailDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Retail Sales & Inventory Analytics System â€” LPIA Buaran")
        self.root.geometry("1080x620")
        self.root.configure(bg="#f1f5f9")
        self.df_asli = pd.DataFrame()
        self.ringkasan = {}
        self.bangun_antarmuka()
        self.muat_ulang_data()

    def bangun_antarmuka(self):
        header = tk.Frame(self.root, bg="#0f172a", padx=18, pady=10)
        header.pack(fill="x")
        tk.Label(header, text="RETAIL SALES & INVENTORY ANALYTICS DASHBOARD",
                 font=("Segoe UI", 13, "bold"), fg="#ffffff", bg="#0f172a").pack(anchor="w")
        tk.Label(header, text="Analisis Transaksi Ritel, Pemantauan Stok Kritis & Laporan Otomatis",
                 font=("Segoe UI", 9), fg="#cbd5e1", bg="#0f172a").pack(anchor="w")

        # Panel 4 Kartu Ringkasan KPI
        frame_kpi = tk.Frame(self.root, bg="#f1f5f9", padx=18, pady=10)
        frame_kpi.pack(fill="x")
        self.var_omzet = tk.StringVar(value="Rp 0")
        self.var_laba = tk.StringVar(value="Rp 0")
        self.var_terlaris = tk.StringVar(value="-")
        self.var_kritis = tk.StringVar(value="0 Produk")

        kartu_info = [
            ("TOTAL OMZET", self.var_omzet, "#0284c7"),
            ("TOTAL LABA BERSIH", self.var_laba, "#059669"),
            ("PRODUK TERLARIS", self.var_terlaris, "#0f172a"),
            ("STOK KRITIS (<=5)", self.var_kritis, "#dc2626"),
        ]
        for i, (judul, var, warna) in enumerate(kartu_info):
            box = tk.Frame(frame_kpi, bg="#ffffff", highlightbackground="#cbd5e1",
                           highlightthickness=1, padx=12, pady=8)
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            frame_kpi.columnconfigure(i, weight=1)
            tk.Label(box, text=judul, font=("Segoe UI", 8, "bold"), fg="#64748b", bg="#ffffff").pack(anchor="w")
            tk.Label(box, textvar=var, font=("Segoe UI", 11, "bold"), fg=warna, bg="#ffffff").pack(anchor="w")

        # Toolbar Filter & Tombol Aksi
        ctrl = tk.Frame(self.root, bg="#f1f5f9", padx=18, pady=4)
        ctrl.pack(fill="x")
        tk.Label(ctrl, text="Kategori:", font=("Segoe UI", 9, "bold"), bg="#f1f5f9").pack(side="left")
        self.combo_kat = ttk.Combobox(
            ctrl, values=["Semua Kategori", "Komputer", "Aksesoris", "Audio", "Penyimpanan", "Jaringan"],
            state="readonly", width=16)
        self.combo_kat.current(0)
        self.combo_kat.pack(side="left", padx=(5, 12))
        self.combo_kat.bind("<<ComboboxSelected>>", self.terapkan_filter)

        self.var_cek_kritis = tk.BooleanVar(value=False)
        tk.Checkbutton(ctrl, text="Hanya Stok Kritis", variable=self.var_cek_kritis,
                       command=self.terapkan_filter, bg="#f1f5f9", font=("Segoe UI", 9)).pack(side="left")

        tk.Button(ctrl, text="Ekspor CSV", command=self.ekspor_csv, bg="#059669", fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), padx=10, relief="flat").pack(side="right", padx=(6, 0))
        tk.Button(ctrl, text="Tampilkan Grafik", command=self.buka_grafik, bg="#0284c7", fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), padx=10, relief="flat").pack(side="right", padx=(6, 0))
        tk.Button(ctrl, text="Refresh", command=self.muat_ulang_data, bg="#334155", fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), padx=10, relief="flat").pack(side="right")

         # Tabel Treeview Data Produk
        frame_tbl = tk.Frame(self.root, bg="#f1f5f9", padx=18, pady=8)
        frame_tbl.pack(fill="both", expand=True)
        cols = ("kode", "nama", "kat", "terjual", "omzet", "laba", "margin", "stok", "status")
        self.tabel = ttk.Treeview(frame_tbl, columns=cols, show="headings", height=14)
        spek_kolom = [
            ("kode", "Kode", 75, "center"), ("nama", "Nama Produk", 205, "w"),
            ("kat", "Kategori", 100, "center"), ("terjual", "Terjual", 65, "center"),
            ("omzet", "Total Omzet", 125, "e"), ("laba", "Laba Bersih", 125, "e"),
            ("margin", "Margin", 70, "center"), ("stok", "Stok", 60, "center"),
            ("status", "Status Stok", 140, "center"),
        ]
        for cid, teks, lebar, align in spek_kolom:
            self.tabel.heading(cid, text=teks)
            self.tabel.column(cid, width=lebar, anchor=align)
        sb = ttk.Scrollbar(frame_tbl, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=sb.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def muat_ulang_data(self):
        try:
            self.df_asli, self.ringkasan = muat_dan_analisis_data(FILE_SUMBER)
            self.var_omzet.set(format_rupiah(self.ringkasan["total_omzet"]))
            self.var_laba.set(format_rupiah(self.ringkasan["total_laba"]))
            self.var_terlaris.set(self.ringkasan["terlaris"])
            self.var_kritis.set(f"{self.ringkasan['jumlah_kritis']} Produk Kritis")
            self.terapkan_filter()
        except Exception as err:
            messagebox.showerror("Error Data", str(err))

    def terapkan_filter(self, event=None):
        df_sub = self.df_asli.copy()
        if self.combo_kat.get() != "Semua Kategori":
            df_sub = df_sub[df_sub["kategori"] == self.combo_kat.get()]
        if self.var_cek_kritis.get():
            df_sub = df_sub[df_sub["sisa_stok"] <= BATAS_STOK_KRITIS]
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        for _, r in df_sub.iterrows():
            self.tabel.insert("", "end", values=(
                r["kode_produk"], r["nama_produk"], r["kategori"], f"{r['terjual']} unit",
                format_rupiah(r["total_pendapatan"]), format_rupiah(r["laba_bersih"]),
                f"{r['margin_persen']}%", r["sisa_stok"], r["status_stok"]
            ))

    def buka_grafik(self):
        if not self.df_asli.empty:
            tampilkan_grafik_analisis(self.df_asli)

    def ekspor_csv(self):
        if not self.df_asli.empty:
            self.df_asli.to_csv(FILE_LAPORAN, index=False)
            messagebox.showinfo("Sukses", f"Laporan tersimpan: {FILE_LAPORAN}")

if __name__ == "__main__":
    _, info = muat_dan_analisis_data(FILE_SUMBER)
    print("=" * 52)
    print("RINGKASAN ANALISIS PENJUALAN RITEL")
    print("=" * 52)
    print(f"Total Omzet      : {format_rupiah(info['total_omzet'])}")
    print(f"Total Laba       : {format_rupiah(info['total_laba'])}")
    print(f"Rata-rata Margin : {info['rata_margin']}%")
    print(f"Produk Terlaris  : {info['terlaris']}")
    print(f"Stok Kritis      : {info['jumlah_kritis']} produk")
    print("=" * 52)

    root = tk.Tk()
    app = AplikasiRetailDashboard(root)
    root.mainloop()
