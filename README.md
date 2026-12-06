# Kos Expense & Split Bill Tracker

Aplikasi web berbasis Python dan Streamlit untuk membantu anak kos mencatat pengeluaran harian, membagi tagihan patungan (*split bill*), serta memantau ringkasan laporan keuangan per kategori secara otomatis.

## Fitur Utama
- **Catat Pengeluaran:** Input transaksi harian (`Tanggal`, `Keterangan`, `Kategori`, `Nominal`) dengan validasi input dan deteksi kategori otomatis (`Makan`, `Listrik`, `Laundry`, `Minimarket`, `Lainnya`).
- **Kalkulator Split Bill:** Hitung pembagian tagihan secara bagi rata maupun per item, lengkap dengan opsi pembulatan dan tombol simpan porsi pribadi langsung ke catatan pengeluaran.
- **Laporan & Visualisasi:** Menampilkan total pengeluaran, grafik batang per kategori, filter transaksi, hapus riwayat transaksi, serta ekspor laporan ke file CSV.

## Struktur Proyek & Pembagian Tugas
| File | Pemilik | Tanggung Jawab |
| :--- | :--- | :--- |
| `app.py` | Zara | Antarmuka web Streamlit (3 Tab navigasi) & visualisasi grafik |
| `splitt_bill.py` | Naya | Setup repositori, admin GitHub, & logika perhitungan patungan |
| `data_manager.py` | Javier | Manajemen database CSV (`data/pengeluaran.csv`), validasi input, & auto-kategori |

## Cara Instalasi & Menjalankan Aplikasi
1. **Clone repositori**
   ```bash
   git clone [https://github.com/javie10/kos-expense-ocr.git](https://github.com/javie10/kos-expense-ocr.git)
   cd kos-expense-ocr
   ```

2. **Buat dan aktifkan Virtual Environment**
   ```bash
   python -m venv venv
   ```
   - **Windows (PowerShell):**
```powershell
venv\Scripts\activate
```
   - **macOS / Linux:**
```bash
source venv/bin/activate
```

3. **Instal library yang dibutuhkan**
   ```bash
   pip install -r requirements.txt
   ```
   *(Alternatif jika `pip` diblokir kebijakan Windows: `python -m pip install -r requirements.txt`)*

4. **Jalankan aplikasi Streamlit**
   ```bash
   streamlit run app.py
   ```
   *(Alternatif Windows: `python -m streamlit run app.py`)*

5. **Akses aplikasi**
   Browser akan terbuka otomatis di `http://localhost:8501`. Folder `data/` dan file `data/pengeluaran.csv` akan dibuat secara otomatis saat transaksi pertama disimpan.