from datetime import date
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Kos Expense & Split Bill", layout="wide")
st.title("💸 Kos Expense & Split Bill")

# --- DUMMY FUNCTIONS (sementara sebelum fungsi asli dari Javier & Naya siap) ---
def dummy_simpan_data(tanggal, keterangan, kategori, nominal):
    if "dummy_df" not in st.session_state:
        st.session_state.dummy_df = pd.DataFrame(
            columns=["Tanggal", "Keterangan", "Kategori", "Nominal"]
        )
    new_row = pd.DataFrame([{
        "Tanggal": str(tanggal),
        "Keterangan": keterangan,
        "Kategori": kategori,
        "Nominal": nominal,
    }])
    st.session_state.dummy_df = pd.concat(
        [st.session_state.dummy_df, new_row], ignore_index=True
    )
    return True

def dummy_baca_data():
    if "dummy_df" not in st.session_state:
        st.session_state.dummy_df = pd.DataFrame(
            columns=["Tanggal", "Keterangan", "Kategori", "Nominal"]
        )
    return st.session_state.dummy_df

def dummy_bagi_rata(total, jumlah_orang):
    if jumlah_orang <= 0:
        return 0
    return total / jumlah_orang

# --- 3 TAB UTAMA ---
tab1, tab2, tab3 = st.tabs([
    "📝 Catat Pengeluaran",
    "🧮 Kalkulator Split Bill",
    "📊 Laporan & Grafik",
])

# TAB 1: Catat Pengeluaran
with tab1:
    st.subheader("Catat Pengeluaran Baru")
    with st.form("form_pengeluaran", clear_on_submit=True):
        tanggal = st.date_input("Tanggal", value=date.today())
        keterangan = st.text_input("Nama Toko / Keterangan", placeholder="Contoh: Warteg Bahari / Token Listrik")
        kategori = st.selectbox(
            "Kategori",
            ["Makan", "Listrik", "Laundry", "Minimarket", "Lainnya"],
        )
        nominal = st.number_input("Nominal Harga (Rp)", min_value=0, step=1000)
        submitted = st.form_submit_button("Simpan Pengeluaran")

        if submitted:
            if not keterangan.strip() or nominal <= 0:
                st.warning("Isi keterangan dan nominal lebih dari 0 dulu ya.")
            else:
                dummy_simpan_data(tanggal, keterangan.strip(), kategori, nominal)
                st.success("Pengeluaran berhasil disimpan (dummy)!")

# TAB 2: Kalkulator Split Bill
with tab2:
    st.subheader("Kalkulator Split Bill")
    mode = st.radio("Mode Patungan", ["Bagi Rata", "Per Orang (Manual)"], horizontal=True)

    if mode == "Bagi Rata":
        total_bill = st.number_input("Total Tagihan (Rp)", min_value=0, step=1000, key="total_rata")
        jumlah_orang = st.number_input("Jumlah Orang", min_value=1, step=1, value=2)
        porsi_saya = dummy_bagi_rata(total_bill, jumlah_orang)
        st.info(f"Estimasi per orang: **Rp {porsi_saya:,.0f}**")

        if st.button("Simpan Porsi Saya ke Pengeluaran"):
            dummy_simpan_data(date.today(), "Split Bill (Bagi Rata)", "Makan", porsi_saya)
            st.success("Porsi lu sudah masuk ke data pengeluaran (dummy)!")
    else:
        st.write("Atur porsi masing-masing orang:")
        porsi_saya = st.number_input("Porsi Saya (Rp)", min_value=0, step=1000, key="porsi_saya")
        porsi_teman = st.number_input("Porsi Teman (Rp)", min_value=0, step=1000, key="porsi_teman")
        st.info(f"Total tagihan: **Rp {porsi_saya + porsi_teman:,.0f}** | Bagian lu: **Rp {porsi_saya:,.0f}**")

        if st.button("Simpan Porsi Saya ke Pengeluaran", key="simpan_manual"):
            dummy_simpan_data(date.today(), "Split Bill (Per Orang)", "Makan", porsi_saya)
            st.success("Porsi lu sudah masuk ke data pengeluaran (dummy)!")

# TAB 3: Laporan & Grafik
with tab3:
    st.subheader("Laporan & Visualisasi")
    df = dummy_baca_data()

    if df.empty:
        st.info("Belum ada data pengeluaran. Coba input lewat Tab 1 atau Tab 2 dulu.")
    else:
        kategori_list = ["Semua"] + sorted(df["Kategori"].dropna().unique().tolist())
        pilihan_kat = st.selectbox("Filter Kategori", kategori_list)

        filtered_df = df if pilihan_kat == "Semua" else df[df["Kategori"] == pilihan_kat]
        total_pengeluaran = filtered_df["Nominal"].sum()

        st.metric("Total Pengeluaran", f"Rp {total_pengeluaran:,.0f}")

        st.write("**Pengeluaran per Kategori**")
        chart_data = filtered_df.groupby("Kategori")["Nominal"].sum()
        st.bar_chart(chart_data)

        st.write("**Riwayat Transaksi**")
        st.dataframe(filtered_df, use_container_width=True)

        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Laporan CSV",
            data=csv_bytes,
            file_name="laporan_pengeluaran.csv",
            mime="text/csv",
        )