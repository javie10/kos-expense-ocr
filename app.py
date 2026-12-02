from datetime import date
import pandas as pd
import streamlit as st

from splitt_bill import (
    buat_teks_tagihan,
    format_rupiah,
    hitung_split_per_item,
    hitung_split_rata,
    susun_pesanan_orang,
)

st.set_page_config(page_title="Saku Mahasiswa", layout="wide")
st.title("Saku Mahasiswa")

# --- DUMMY FUNCTIONS (sementara sebelum fungsi asli dari Javier siap) ---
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
    mode = st.radio("Mode Patungan", ["Bagi Rata", "Per Item"], horizontal=True)
    judul_bill = st.text_input("Judul Tagihan (opsional)", placeholder="Contoh: Makan Siang Kantin / GoFood")
    pembulatan = st.selectbox("Pembulatan ke Kelipatan", [100, 500, 1000, 1], index=0)

    if mode == "Bagi Rata":
        col1, col2 = st.columns(2)
        with col1:
            total_bill = st.number_input("Total Tagihan (Rp)", min_value=0, step=1000, key="total_rata")
            jumlah_orang = st.number_input("Jumlah Orang", min_value=1, step=1, value=2, key="jml_orang_rata")
        with col2:
            nama_input = st.text_input(
                "Nama Orang (pisahkan koma, opsional)",
                placeholder="Contoh: Zahra, Naya, Budi",
                key="nama_rata",
            )
            nama_saya = st.text_input("Nama Anda (untuk simpan porsi ke pengeluaran)", value="Zahra", key="nama_saya_rata")

        daftar_nama_rata = None
        if nama_input.strip():
            daftar_nama_rata = [n.strip() for n in nama_input.split(",") if n.strip()]

        if total_bill > 0:
            try:
                hasil_rata = hitung_split_rata(
                    total_harga=total_bill,
                    jumlah_orang=jumlah_orang,
                    nama_orang=daftar_nama_rata,
                    pembulatan=pembulatan,
                )

                st.write("**Rincian Bagian per Orang:**")
                for org in hasil_rata["orang"]:
                    st.write(f"- **{org['nama']}**: {format_rupiah(org['total'])}")

                # Cari porsi orang yang dipilih (default orang pertama jika nama tidak ketemu)
                porsi_simpan = hasil_rata["orang"][0]["total"]
                for org in hasil_rata["orang"]:
                    if org["nama"].lower() == nama_saya.strip().lower():
                        porsi_simpan = org["total"]
                        break

                if st.button("Simpan Porsi Saya ke Pengeluaran", key="simpan_rata"):
                    ket = judul_bill.strip() or "Split Bill (Bagi Rata)"
                    dummy_simpan_data(date.today(), ket, "Makan", porsi_simpan)
                    st.success(f"Porsi {format_rupiah(porsi_simpan)} sudah masuk ke data pengeluaran (dummy)!")

                with st.expander("📋 Teks Siap Kirim WhatsApp"):
                    teks_wa = buat_teks_tagihan(hasil_rata, judul=judul_bill.strip() or None)
                    st.code(teks_wa, language="text")

            except ValueError as e:
                st.error(str(e))
        else:
            st.info("Masukkan total tagihan lebih dari Rp 0 untuk menghitung split bill.")

    else:
        daftar_orang_str = st.text_input(
            "Daftar Orang (pisahkan koma)",
            value="Zahra, Naya",
            key="daftar_orang_item",
        )
        daftar_nama = [n.strip() for n in daftar_orang_str.split(",") if n.strip()]

        col_biaya1, col_biaya2, col_biaya3 = st.columns(3)
        with col_biaya1:
            ongkir_pajak = st.number_input("Ongkir / Pajak (Rp)", min_value=0, step=1000, value=0)
        with col_biaya2:
            diskon = st.number_input("Diskon (Rp)", min_value=0, step=1000, value=0)
        with col_biaya3:
            cara_biaya = st.selectbox("Cara Bagi Ongkir/Pajak/Diskon", ["proporsional", "merata"])

        jumlah_item = st.number_input("Jumlah Jenis Item", min_value=1, max_value=30, value=2, step=1)
        daftar_item = []

        for idx in range(int(jumlah_item)):
            st.markdown(f"**Item #{idx + 1}**")
            c1, c2, c3, c4 = st.columns([3, 2, 1, 3])
            with c1:
                nama_item = st.text_input("Nama Item", key=f"item_nama_{idx}", placeholder="Contoh: Nasi Goreng")
            with c2:
                harga_item = st.number_input("Harga Satuan (Rp)", min_value=0, step=1000, key=f"item_harga_{idx}")
            with c3:
                qty_item = st.number_input("Qty", min_value=1, step=1, value=1, key=f"item_qty_{idx}")
            with c4:
                pemesan_item = st.multiselect(
                    "Pemesan",
                    options=daftar_nama,
                    default=daftar_nama[:1] if daftar_nama else [],
                    key=f"item_pemesan_{idx}",
                )

            if nama_item.strip() or harga_item > 0:
                daftar_item.append({
                    "nama": nama_item.strip(),
                    "harga": harga_item,
                    "jumlah": qty_item,
                    "pemesan": pemesan_item,
                })

        if st.button("Hitung Split Per Item", key="btn_hitung_item"):
            try:
                pesanan_orang = susun_pesanan_orang(daftar_item, daftar_nama)
                hasil_item = hitung_split_per_item(
                    dict_pesanan_orang=pesanan_orang,
                    ongkir_pajak=ongkir_pajak,
                    diskon=diskon,
                    pembulatan=pembulatan,
                    cara_biaya=cara_biaya,
                )
                st.session_state["hasil_split_item"] = hasil_item
            except ValueError as e:
                st.error(str(e))

        if "hasil_split_item" in st.session_state:
            hasil_item = st.session_state["hasil_split_item"]
            st.success(f"Total Tagihan Akhir: **{format_rupiah(hasil_item['total_tagihan'])}**")

            for org in hasil_item["orang"]:
                with st.container(border=True):
                    st.write(f"**{org['nama']}** — Total: **{format_rupiah(org['total'])}**")
                    for p in org["pesanan"]:
                        ket_p = p["nama"]
                        if p["jumlah"] > 1:
                            ket_p += f" x{p['jumlah']}"
                        if p["dibagi"] > 1:
                            ket_p += f" (dibagi {p['dibagi']})"
                        st.caption(f"• {ket_p}: {format_rupiah(p['bagian'])}")
                    st.caption(
                        f"Subtotal: {format_rupiah(org['subtotal'])} | "
                        f"Ongkir/Pajak: {format_rupiah(org['ongkir_pajak'])} | "
                        f"Diskon: -{format_rupiah(org['diskon'])} | "
                        f"Penyesuaian: {format_rupiah(org['pembulatan'])}"
                    )

            if hasil_item["orang"]:
                pilihan_orang_simpan = st.selectbox(
                    "Simpan bagian siapa ke pengeluaran?",
                    options=[o["nama"] for o in hasil_item["orang"]],
                    key="pilih_simpan_item",
                )
                porsi_orang = next(
                    (o["total"] for o in hasil_item["orang"] if o["nama"] == pilihan_orang_simpan),
                    0,
                )
                if st.button("Simpan Porsi ke Pengeluaran", key="simpan_item"):
                    ket = judul_bill.strip() or f"Split Bill ({pilihan_orang_simpan})"
                    dummy_simpan_data(date.today(), ket, "Makan", porsi_orang)
                    st.success(f"Porsi {pilihan_orang_simpan} ({format_rupiah(porsi_orang)}) masuk ke pengeluaran (dummy)!")

            with st.expander("📋 Teks Siap Kirim WhatsApp"):
                teks_wa_item = buat_teks_tagihan(hasil_item, judul=judul_bill.strip() or None)
                st.code(teks_wa_item, language="text")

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