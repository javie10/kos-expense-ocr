import os
import re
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

def tebak_kategori(teks_keterangan: str) -> str:
    """Menebak kategori pengeluaran otomatis berdasarkan kata kunci pada keterangan."""
    if not teks_keterangan or not isinstance(teks_keterangan, str):
        return "Lainnya"

    teks = teks_keterangan.lower().strip()

    kata_kunci = {
        "Makan": [
            "warteg", "kopi", "makan", "nasi", "ayam", "bakso", "mie",
            "soto", "geprek", "gofood", "grabfood", "shopeefood", "kantin", "minum"
        ],
        "Listrik": [
            "token", "pln", "listrik", "kwh", "tagihan listrik"
        ],
        "Laundry": [
            "laundry", "cuci", "setrika", "deterjen", "pewangi"
        ],
        "Minimarket": [
            "indomaret", "alfamart", "alfamidi", "lawson", "familymart",
            "minimarket", "sabun", "tisu", "galon", "aqua"
        ],
    }

    for kategori, daftar_kata in kata_kunci.items():
        for kata in daftar_kata:
            if re.search(rf"\b{re.escape(kata)}\b", teks):
                return kategori

    return "Lainnya"

if __name__ == "__main__":
    contoh_tes = [
        "Beli token PLN 50rb",
        "WARTEG siang + es teh",
        "Cuci baju laundry kiloan",
        "Belanja sabun di Indomaret",
        "Fotokopi diktat kuliah",
        "Iuran kas kelas",
    ]

    for teks in contoh_tes:
        print(f"'{teks}' -> {tebak_kategori(teks)}")