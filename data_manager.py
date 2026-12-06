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

if __name__ == "__main__":
    sukses_1 = simpan_data("2026-12-05", "Warteg Bahari", "Makan", 18000)
    sukses_2 = simpan_data("2026-12-05", "Token PLN", "Listrik", 50000)
    gagal_tes = simpan_data("2026-12-05", "", "Makan", -5000)

    print("Simpan 1:", sukses_1)
    print("Simpan 2:", sukses_2)
    print("Tes input ngawur (harus False):", gagal_tes)
    print("\nIsi CSV saat ini:")
    print(baca_data())