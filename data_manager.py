import os
import pandas as pd

FOLDER_DATA = "data"
FILE_CSV = os.path.join(FOLDER_DATA, "pengeluaran.csv")
KOLOM = ["Tanggal", "Keterangan", "Kategori", "Nominal"]

def baca_data() -> pd.DataFrame:
    """Membaca data dari data/pengeluaran.csv menjadi DataFrame pandas."""
    if not os.path.exists(FILE_CSV):
        return pd.DataFrame(columns=KOLOM)

    try:
        df = pd.read_csv(FILE_CSV)
        if df.empty:
            return pd.DataFrame(columns=KOLOM)
        return df
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=KOLOM)

    
def simpan_data(tanggal: str, keterangan: str, kategori: str, nominal: float) -> bool:
    """Menyimpan satu transaksi baru ke data/pengeluaran.csv."""
    # 1. Validasi agar input kosong atau nominal tidak masuk akal ditolak
    if not str(keterangan).strip():
        return False
    try:
        nominal_angka = int(nominal)
        if nominal_angka <= 0:
            return False
    except (ValueError, TypeError):
        return False

    # 2. Pastikan folder data/ ada, lalu muat tabel lama
    os.makedirs(FOLDER_DATA, exist_ok=True)
    df = baca_data()

    # 3. Siapkan 1 baris transaksi baru
    data_baru = pd.DataFrame([{
        "Tanggal": str(tanggal),
        "Keterangan": str(keterangan).strip(),
        "Kategori": str(kategori).strip(),
        "Nominal": nominal_angka
    }])

    # 4. Gabungkan dengan data lama lalu simpan ke CSV
    if df.empty:
        df = data_baru
    else:
        df = pd.concat([df, data_baru], ignore_index=True)

    df.to_csv(FILE_CSV, index=False)
    return True
def hapus_data(index_baris: int) -> bool:
    """Menghapus satu baris transaksi berdasarkan nomor index lalu menyimpan ulang ke CSV."""
    df = baca_data()

    if df.empty:
        return False

    try:
        idx = int(index_baris)
    except (ValueError, TypeError):
        return False

    if idx not in df.index:
        return False

    df = df.drop(index=idx).reset_index(drop=True)
    df.to_csv(FILE_CSV, index=False)
    return True

if __name__ == "__main__":
    print("Data sebelum dihapus:")
    print(baca_data())

    print("\nTes hapus index ngawur (99, harus False):", hapus_data(99))
    print("Tes hapus index 0 (harus True):", hapus_data(0))

    print("\nData setelah index 0 dihapus:")
    print(baca_data())