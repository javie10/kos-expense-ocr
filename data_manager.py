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


if __name__ == "__main__":
    data_awal = baca_data()
    print("Hasil baca_data():")
    print(data_awal)