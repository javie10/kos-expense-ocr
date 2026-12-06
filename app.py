from datetime import date
import streamlit as st

from data_manager import baca_data, simpan_data
from splitt_bill import (
    buat_teks_tagihan,
    format_rupiah,
    hitung_split_per_item,
    hitung_split_rata,
    perse_nominal,
    susun_pesanan_orang,
)

st.set_page_config(page_title="SakuMahasiswa", layout="wide")

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Catat Pengeluaran"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #F8FAFC !important;
    }

    [data-testid="stHeader"] {
        background: rgba(22, 32, 51, 0.72) !important;
    }

    [data-testid="stAppViewContainer"] {
        background: linear-gradient(145deg, #162033 0%, #1F2D47 62%, #2B2A44 100%) !important;
        background-attachment: fixed !important;
    }

    .block-container {
        padding-top: 2.2rem !important;
        max-width: 1120px !important;
    }

    h1, h2, h3 {
        color: #FCE7F3 !important;
    }

    label, .stMarkdown p, .stRadio label, .stSelectbox label,
    .stTextInput label, .stNumberInput label, .stDateInput label, .stMultiSelect label {
        color: #F8FAFC !important;
        font-weight: 600 !important;
    }

    .stCaption, [data-testid="stCaptionContainer"], small {
        color: #CBD5E1 !important;
    }

    input, textarea,
    [data-baseweb="input"], [data-baseweb="input"] > div,
    [data-baseweb="select"], [data-baseweb="select"] > div,
    [data-testid="stNumberInput"] div[data-baseweb="input"] {
        background-color: #1E2C46 !important;
        color: #F8FAFC !important;
        border-color: rgba(148, 163, 184, 0.28) !important;
    }

    [data-testid="stNumberInput"] button {
        background-color: #263654 !important;
        color: #F8FAFC !important;
        border-color: rgba(148, 163, 184, 0.28) !important;
    }

    .st-key-top_navbar {
        background: linear-gradient(90deg, #243554 0%, #2D3B5E 58%, #3B3959 100%) !important;
        border: 1px solid rgba(242, 140, 177, 0.30) !important;
        border-radius: 999px !important;
        padding: 12px 34px !important;
        margin-bottom: 24px !important;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.35) !important;
    }

    .st-key-top_navbar [data-testid="stHorizontalBlock"] {
        align-items: center !important;
        gap: 0.35rem !important;
    }
    .st-key-top_navbar [data-testid="column"],
    .st-key-top_navbar [data-testid="stVerticalBlock"],
    .st-key-top_navbar [data-testid="stMarkdownContainer"] {
        display: flex !important;
        align-items: center !important;
        margin-bottom: 0 !important;
    }

    .navbar-brand {
        font-size: 1.9rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em !important;
        background: linear-gradient(90deg, #FF7EB0 0%, #FFB8D2 65%, #FFE4EE 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        color: #FF7EB0 !important;
        filter: drop-shadow(0 2px 10px rgba(255, 126, 176, 0.35)) !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.15 !important;
        white-space: nowrap !important;
    }

    .st-key-top_navbar .stButton > button,
    .st-key-top_navbar .stButton > button:focus,
    .st-key-top_navbar .stButton > button:active {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0.3rem 0.25rem !important;
        min-height: unset !important;
        line-height: 1.2 !important;
        color: #CBD5E1 !important;
        font-weight: 400 !important;
        text-decoration: none !important;
        white-space: nowrap !important;
    }

    .st-key-top_navbar .stButton > button:hover {
        background: transparent !important;
        background-color: transparent !important;
        color: #FCE7F3 !important;
        text-decoration: underline !important;
    }

    .st-key-top_navbar .stButton > button[kind="primary"],
    .st-key-top_navbar .stButton > button[kind="primary"]:focus,
    .st-key-top_navbar .stButton > button[kind="primary"]:active,
    .st-key-top_navbar .stButton > button[kind="primary"]:hover {
        background: transparent !important;
        background-color: transparent !important;
        color: #F28CB1 !important;
        font-weight: 700 !important;
        text-decoration: underline !important;
        text-underline-offset: 6px !important;
        text-decoration-thickness: 2px !important;
    }

    [data-testid="stForm"],
    [data-testid="stVerticalBlockBorderWrapper"]:not(.st-key-top_navbar) {
        background: rgba(34, 48, 74, 0.78) !important;
        border: 1px solid rgba(148, 163, 184, 0.24) !important;
        border-radius: 18px !important;
        padding: 16px 20px !important;
    }

    [data-testid="stMetric"] {
        background: rgba(34, 48, 74, 0.78) !important;
        border: 1px solid rgba(242, 140, 177, 0.30) !important;
        border-radius: 16px !important;
        padding: 12px 16px !important;
    }

    [data-testid="stForm"] .stFormSubmitButton > button,
    [data-testid="stDownloadButton"] > button,
    [data-testid="stVerticalBlockBorderWrapper"]:not(.st-key-top_navbar) .stButton > button {
        background-color: #F28CB1 !important;
        color: #162033 !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }

    [data-testid="stForm"] .stFormSubmitButton > button:hover,
    [data-testid="stDownloadButton"] > button:hover,
    [data-testid="stVerticalBlockBorderWrapper"]:not(.st-key-top_navbar) .stButton > button:hover {
        background-color: #F9A8C6 !important;
        color: #162033 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def parse_daftar_nama(teks_nama):
    nama_bersih = []
    terlihat = set()
    duplikat = []
    for bagian in str(teks_nama).split(","):
        bersih = " ".join(bagian.strip().split())
        if not bersih:
            continue
        kunci = bersih.lower()
        if kunci in terlihat:
            if bersih not in duplikat:
                duplikat.append(bersih)
        else:
            terlihat.add(kunci)
            nama_bersih.append(bersih)
    return nama_bersih, duplikat


with st.container(border=True, key="top_navbar"):
    col_brand, col_spacer, col_nav1, col_nav2, col_nav3 = st.columns([3.2, 2.6, 1.35, 0.95, 1.35])
    with col_brand:
        st.markdown('<p class="navbar-brand">SakuMahasiswa</p>', unsafe_allow_html=True)
    with col_spacer:
        st.empty()
    with col_nav1:
        if st.button(
            "Catat Pengeluaran",
            use_container_width=True,
            type="primary" if st.session_state.active_tab == "Catat Pengeluaran" else "secondary",
        ):
            st.session_state.active_tab = "Catat Pengeluaran"
            st.rerun()
    with col_nav2:
        if st.button(
            "Split Bill",
            use_container_width=True,
            type="primary" if st.session_state.active_tab == "Split Bill" else "secondary",
        ):
            st.session_state.active_tab = "Split Bill"
            st.rerun()
    with col_nav3:
        if st.button(
            "Laporan & Grafik",
            use_container_width=True,
            type="primary" if st.session_state.active_tab == "Laporan & Grafik" else "secondary",
        ):
            st.session_state.active_tab = "Laporan & Grafik"
            st.rerun()


if st.session_state.active_tab == "Catat Pengeluaran":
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
                if simpan_data(str(tanggal), keterangan.strip(), kategori, nominal):
                    st.success("Pengeluaran berhasil disimpan!")
                else:
                    st.error("Gagal menyimpan pengeluaran. Cek kembali input.")


elif st.session_state.active_tab == "Split Bill":
    st.subheader("Kalkulator Split Bill")
    with st.container(border=True):
        mode = st.radio("Mode Patungan", ["Bagi Rata", "Per Item"], horizontal=True)
        col_top1, col_top2 = st.columns([2, 1])
        with col_top1:
            judul_bill = st.text_input("Judul Tagihan (opsional)", placeholder="Contoh: Makan Siang Kantin / GoFood")
        with col_top2:
            pembulatan = st.selectbox("Pembulatan ke Kelipatan", [100, 500, 1000, 1], index=0)

    if mode == "Bagi Rata":
        with st.container(border=True):
            col1, col2 = st.columns(2)
            with col1:
                total_bill_str = st.text_input(
                    "Total Tagihan (Rp)",
                    placeholder="Contoh: 100.000",
                    key="total_rata_str",
                )
                jumlah_orang = st.number_input("Jumlah Orang", min_value=1, step=1, value=3, key="jml_orang_rata")
            with col2:
                nama_input = st.text_input(
                    "Nama Orang (pisahkan koma, opsional)",
                    placeholder="Contoh: Zahra, Naya, Javier",
                    key="nama_rata",
                )
                daftar_nama_rata, duplikat_rata = parse_daftar_nama(nama_input)
                if duplikat_rata:
                    st.warning("Nama duplikat (termasuk beda huruf besar/kecil): " + ", ".join(duplikat_rata))

                opsi_nama_anda = daftar_nama_rata if daftar_nama_rata else [
                    f"Orang {i}" for i in range(1, int(jumlah_orang) + 1)
                ]
                nama_saya = st.selectbox(
                    "Pilih Nama Anda (untuk simpan porsi ke pengeluaran)",
                    options=opsi_nama_anda,
                    key="nama_saya_rata",
                )

        if total_bill_str.strip():
            try:
                if duplikat_rata:
                    raise ValueError(
                        "Ada nama yang sama (meski beda huruf besar/kecil): "
                        + ", ".join(duplikat_rata)
                    )
                total_bill = perse_nominal(total_bill_str, default=0)
                if total_bill <= 0:
                    st.info("Masukkan total tagihan lebih dari Rp 0 untuk menghitung split bill.")
                else:
                    hasil_rata = hitung_split_rata(
                        total_harga=total_bill,
                        jumlah_orang=jumlah_orang,
                        nama_orang=daftar_nama_rata if daftar_nama_rata else None,
                        pembulatan=pembulatan,
                    )

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Tagihan Asli", format_rupiah(hasil_rata["total_tagihan"]))
                    m2.metric("Total Setelah Pembulatan", format_rupiah(hasil_rata["total_setelah_pembulatan"]))
                    m3.metric("Selisih Pembulatan", f"+{format_rupiah(hasil_rata['selisih_pembulatan'])}")

                    with st.container(border=True):
                        st.write("**Rincian Bagian per Orang:**")
                        for org in hasil_rata["orang"]:
                            st.write(f"- **{org['nama']}**: {format_rupiah(org['total'])}")

                        porsi_simpan = next(
                            (
                                org["total"]
                                for org in hasil_rata["orang"]
                                if org["nama"].strip().lower() == nama_saya.strip().lower()
                            ),
                            hasil_rata["orang"][0]["total"],
                        )

                        if st.button("Simpan Porsi Saya ke Pengeluaran", key="simpan_rata"):
                            ket = judul_bill.strip() if judul_bill.strip() else "Split Bill - Bagi Rata"
                            if simpan_data(str(date.today()), ket, "Makan", porsi_simpan):
                                st.success(f"Porsi {nama_saya} ({format_rupiah(porsi_simpan)}) sudah masuk ke data pengeluaran!")
                            else:
                                st.error("Gagal menyimpan porsi ke data pengeluaran.")

                    with st.expander("📋 Teks Siap Kirim WhatsApp"):
                        teks_wa = buat_teks_tagihan(hasil_rata, judul=judul_bill.strip() or None)
                        st.code(teks_wa, language="text")

            except ValueError as e:
                st.error(str(e))
        else:
            st.info("Masukkan total tagihan lebih dari Rp 0 untuk menghitung split bill.")

    else:
        error_item_msg = None
        with st.container(border=True):
            daftar_orang_str = st.text_input(
                "Daftar Orang (pisahkan koma)",
                value="Zahra, Naya, Javier",
                key="daftar_orang_item",
            )
            daftar_nama, duplikat_item = parse_daftar_nama(daftar_orang_str)
            if duplikat_item:
                st.warning(
                    "Nama duplikat (termasuk beda huruf besar/kecil): "
                    + ", ".join(duplikat_item)
                )

            col_biaya1, col_biaya2, col_biaya3 = st.columns(3)
            with col_biaya1:
                ongkir_pajak_str = st.text_input("Ongkir / Pajak (Rp)", value="0", placeholder="Contoh: 12.000")
            with col_biaya2:
                diskon_str = st.text_input("Diskon (Rp)", value="0", placeholder="Contoh: 5.000")
            with col_biaya3:
                cara_biaya = st.selectbox("Cara Bagi Ongkir/Pajak/Diskon", ["proporsional", "merata"])

            jumlah_item = st.number_input("Jumlah Jenis Item", min_value=1, max_value=30, value=2, step=1)
            daftar_item = []

            for idx in range(int(jumlah_item)):
                st.markdown(f"**Item #{idx + 1}**")
                c1, c2, c3, c4 = st.columns([2.5, 2, 1, 3.5])
                with c1:
                    nama_item = st.text_input("Nama Item", key=f"item_nama_{idx}", placeholder="Contoh: Nasi Goreng")
                with c2:
                    harga_item_str = st.text_input("Harga Satuan (Rp)", key=f"item_harga_{idx}", placeholder="Contoh: 20.000")
                with c3:
                    qty_item = st.number_input("Qty", min_value=1, step=1, value=1, key=f"item_qty_{idx}")
                with c4:
                    pemesan_item = st.multiselect(
                        "Pemesan",
                        options=daftar_nama,
                        default=daftar_nama[:1] if daftar_nama else [],
                        key=f"item_pemesan_{idx}",
                    )

                if nama_item.strip() or harga_item_str.strip():
                    daftar_item.append({
                        "nama": nama_item.strip(),
                        "harga": harga_item_str.strip() or "0",
                        "jumlah": qty_item,
                        "pemesan": pemesan_item,
                    })

            if st.button("Hitung Split Per Item", key="btn_hitung_item"):
                st.session_state.pop("hasil_split_item", None)
                try:
                    if not daftar_nama:
                        raise ValueError("Daftar orang tidak boleh kosong.")
                    if duplikat_item:
                        raise ValueError(
                            "Ada nama yang sama (meski beda huruf besar/kecil): "
                            + ", ".join(duplikat_item)
                            + ". Tambahkan pembeda, misalnya Naya A dan Naya B."
                        )

                    ongkir_val = perse_nominal(ongkir_pajak_str, default=0)
                    diskon_val = perse_nominal(diskon_str, default=0)
                    pesanan_orang = susun_pesanan_orang(daftar_item, daftar_nama)
                    hasil_item = hitung_split_per_item(
                        dict_pesanan_orang=pesanan_orang,
                        ongkir_pajak=ongkir_val,
                        diskon=diskon_val,
                        pembulatan=pembulatan,
                        cara_biaya=cara_biaya,
                    )
                    st.session_state["hasil_split_item"] = hasil_item
                except ValueError as e:
                    error_item_msg = str(e)

            if error_item_msg:
                st.error(error_item_msg)

        if "hasil_split_item" in st.session_state and not error_item_msg:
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
                        f"Pembulatan: {format_rupiah(org['pembulatan'])}"
                    )

            if hasil_item["orang"]:
                with st.container(border=True):
                    pilihan_orang_simpan = st.selectbox(
                        "Simpan bagian siapa ke pengeluaran?",
                        options=[o["nama"] for o in hasil_item["orang"]],
                        key="pilih_simpan_item",
                    )
                    porsi_orang = next(
                        (
                            o["total"]
                            for o in hasil_item["orang"]
                            if o["nama"].strip().lower() == pilihan_orang_simpan.strip().lower()
                        ),
                        0,
                    )
                    if st.button("Simpan Porsi ke Pengeluaran", key="simpan_item"):
                        ket = judul_bill.strip() if judul_bill.strip() else f"Split Bill - Per Item ({pilihan_orang_simpan})"
                        if simpan_data(str(date.today()), ket, "Makan", porsi_orang):
                            st.success(f"Porsi {pilihan_orang_simpan} ({format_rupiah(porsi_orang)}) masuk ke pengeluaran!")
                        else:
                            st.error("Gagal menyimpan porsi ke data pengeluaran.")

            with st.expander("📋 Teks Siap Kirim WhatsApp"):
                teks_wa_item = buat_teks_tagihan(hasil_item, judul=judul_bill.strip() or None)
                st.code(teks_wa_item, language="text")


elif st.session_state.active_tab == "Laporan & Grafik":
    st.subheader("Laporan & Visualisasi")
    df = baca_data()

    if df.empty:
        st.info("Belum ada data pengeluaran. Coba input lewat Tab Catat Pengeluaran atau Split Bill dulu.")
    else:
        kategori_list = ["Semua"] + sorted(df["Kategori"].dropna().unique().tolist())
        pilihan_kat = st.selectbox("Filter Kategori", kategori_list)

        filtered_df = df if pilihan_kat == "Semua" else df[df["Kategori"] == pilihan_kat]
        total_pengeluaran = filtered_df["Nominal"].sum()

        st.metric("Total Pengeluaran", f"Rp {total_pengeluaran:,.0f}")

        with st.container(border=True):
            st.write("**Pengeluaran per Kategori**")
            chart_data = filtered_df.groupby("Kategori")["Nominal"].sum()
            st.bar_chart(chart_data)

        with st.container(border=True):
            st.write("**Riwayat Transaksi**")
            st.dataframe(filtered_df, use_container_width=True)

            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Laporan CSV",
                data=csv_bytes,
                file_name="laporan_pengeluaran.csv",
                mime="text/csv",
            )
