import math


def format_rupiah(angka):
    angka = int(angka)
    tanda = "-" if angka < 0 else ""
    return tanda + "Rp " + f"{abs(angka):,}".replace(",", ".")


def perse_nominal(nilai, default=0):
    if nilai is None:
        return default
    if isinstance(nilai, bool):
        raise ValueError(f"Nominal {nilai} Tidak Valid! Masukin angka saja, misal 20.000")
    if isinstance(nilai, (int, float)):
        if not math.isfinite(nilai) or nilai != int(nilai):
            raise ValueError(f"Nominal {nilai} Tidak Valid! Masukin angka saja, misal 20.000")
        return int(nilai)

    teks = str(nilai).strip().lower().replace("rp", "").strip()
    if not teks:
        return default

    # Jika ada tanda titik di tengah seperti 5.000 atau di awal seperti .000, bersihkan titik ribuan
    # Tolak jika ada format desimal koma atau karakter selain angka dan pemisah ribuan
    if "," in teks:
        raise ValueError(f"Nominal {nilai} Tidak Valid! Masukin angka bulat saja, misal 20.000")

    angka_str = teks.replace(".", "").strip()
    if not angka_str.isdigit():
        raise ValueError(f"Nominal {nilai} Tidak Valid! Masukin angka saja, misal 20.000")
    return int(angka_str)


def _cek_bilangan(nilai, nama_field, minimal=0):
    if nilai is None:
        raise ValueError(f"{nama_field} harus diisi")
    if isinstance(nilai, bool):
        raise ValueError(f"{nama_field} harus berupa angka")

    if isinstance(nilai, str):
        teks = nilai.strip()
        if not teks:
            raise ValueError(f"{nama_field} harus diisi")
        nilai = perse_nominal(teks, default=-1)
        if nilai == -1:
            raise ValueError(f"{nama_field} harus diisi")
    elif isinstance(nilai, (int, float)):
        if not math.isfinite(nilai):
            raise ValueError(f"{nama_field} tidak valid")
        if nilai != int(nilai):
            raise ValueError(f"{nama_field} harus berupa bilangan bulat (tanpa koma)")
        nilai = int(nilai)
    else:
        raise ValueError(f"{nama_field} harus berupa angka")

    if nilai < minimal:
        raise ValueError(f"{nama_field} tidak boleh kurang dari {minimal}")
    return int(nilai)


def _bulatkan_dan_sesuaikan(nilai_mentah, total, kelipatan):
    nilai = [round(v, 6) for v in nilai_mentah]
    hasil = [math.floor(v / kelipatan) * kelipatan for v in nilai]
    sisa = total - sum(hasil)
    if sisa < 0:
        raise ValueError("Terjadi kesalahan pembulatan, periksa kembali data")

    urutan = sorted(range(len(nilai)), key=lambda i: nilai[i] - hasil[i], reverse=True)
    kandidat = [i for i in urutan if nilai[i] > 0] or urutan

    langkah = sisa // kelipatan
    for k in range(langkah):
        hasil[kandidat[k % len(kandidat)]] += kelipatan
    hasil[kandidat[0]] += sisa - langkah * kelipatan
    return hasil


def _rapikan_pesanan(nama_orang, daftar_item, jumlah_orang):
    if not isinstance(daftar_item, (list, tuple)):
        raise ValueError(f"Pesanan {nama_orang} harus berupa daftar item")
    hasil = []
    for item in daftar_item:
        if not isinstance(item, dict):
            raise ValueError(f"Format item milik {nama_orang} tidak valid")
        nama_item = str(item.get("nama", "")).strip()
        if not nama_item:
            raise ValueError(f"Ada item milik {nama_orang} yang namanya kosong")
        harga = _cek_bilangan(item.get("harga"), f"Harga {nama_item}", minimal=1)
        jumlah = _cek_bilangan(item.get("jumlah", 1), f"Jumlah {nama_item}", minimal=1)
        dibagi = _cek_bilangan(item.get("dibagi", 1), f"Pembagi {nama_item}", minimal=1)
        if dibagi > jumlah_orang:
            raise ValueError(
                f"Item {nama_item} dibagi {dibagi} orang, "
                f"padahal hanya ada {jumlah_orang} orang"
            )
        hasil.append({
            "nama": nama_item,
            "harga": harga,
            "jumlah": jumlah,
            "dibagi": dibagi,
            "bagian": harga * jumlah / dibagi,
        })
    return hasil


# =====================================================================
# Split bagi rata
# =====================================================================

def hitung_split_rata(total_harga, jumlah_orang, nama_orang=None, pembulatan=100):
    total = _cek_bilangan(total_harga, "Total harga", minimal=1)
    n = _cek_bilangan(jumlah_orang, "Jumlah orang", minimal=1)
    kelipatan = _cek_bilangan(pembulatan, "Pembulatan", minimal=1)

    if nama_orang is None:
        nama_orang = [f"Orang {i}" for i in range(1, n + 1)]
    elif len(nama_orang) != n:
        raise ValueError("Jumlah nama harus sama dengan jumlah orang")

    nominal_bulat = math.ceil((total / n) / kelipatan) * kelipatan
    total_setelah_pembulatan = nominal_bulat * n
    selisih_pembulatan = total_setelah_pembulatan - total

    return {
        "metode": "rata",
        "total_tagihan": total,
        "total_setelah_pembulatan": total_setelah_pembulatan,
        "jumlah_orang": n,
        "nominal_per_orang": nominal_bulat,
        "selisih_pembulatan": selisih_pembulatan,
        "pembulatan": kelipatan,
        "orang": [{"nama": nama, "total": nominal_bulat} for nama in nama_orang],
    }


# =====================================================================
# Split per item
# =====================================================================

def hitung_split_per_item(
    dict_pesanan_orang,
    ongkir_pajak=0,
    diskon=0,
    pembulatan=100,
    cara_biaya="proporsional",
):
    ongkir_pajak = _cek_bilangan(ongkir_pajak, "Ongkir/pajak", minimal=0)
    diskon = _cek_bilangan(diskon, "Diskon", minimal=0)
    kelipatan = _cek_bilangan(pembulatan, "Pembulatan", minimal=1)
    if cara_biaya not in ("proporsional", "merata"):
        raise ValueError('cara_biaya harus "proporsional" atau "merata"')

    if not isinstance(dict_pesanan_orang, dict) or not dict_pesanan_orang:
        raise ValueError("Belum ada orang yang dimasukkan")
    daftar_nama = list(dict_pesanan_orang)
    n = len(daftar_nama)

    pesanan = []
    for nama in daftar_nama:
        if not isinstance(nama, str) or not nama.strip():
            raise ValueError("Nama orang tidak boleh kosong")
        pesanan.append(_rapikan_pesanan(nama, dict_pesanan_orang[nama], n))

    subtotal_mentah = [sum(p["bagian"] for p in daftar) for daftar in pesanan]
    total_subtotal = sum(subtotal_mentah)
    if total_subtotal <= 0:
        raise ValueError("Belum ada pesanan yang dimasukkan")
    subtotal_bulat = round(total_subtotal)
    if diskon > subtotal_bulat + ongkir_pajak:
        raise ValueError("Diskon tidak boleh melebihi total tagihan")
    total_tagihan = subtotal_bulat + ongkir_pajak - diskon

    if cara_biaya == "proporsional":
        porsi = [s / total_subtotal for s in subtotal_mentah]
    else:
        porsi = [1 / n] * n

    mentah = [s + (ongkir_pajak - diskon) * p for s, p in zip(subtotal_mentah, porsi)]
    if any(m < 0 for m in mentah):
        raise ValueError("Diskon terlalu besar jika dibagi merata, gunakan cara_biaya='proporsional'")

    total_akhir = _bulatkan_dan_sesuaikan(mentah, total_tagihan, kelipatan)
    subtotal = _bulatkan_dan_sesuaikan(subtotal_mentah, subtotal_bulat, 1)
    bagian_biaya = _bulatkan_dan_sesuaikan([ongkir_pajak * p for p in porsi], ongkir_pajak, 1)
    bagian_diskon = _bulatkan_dan_sesuaikan([diskon * p for p in porsi], diskon, 1)

    orang = []
    for i, nama in enumerate(daftar_nama):
        # Selisih total akhir setelah pembulatan kelipatan terhadap porsi mentah
        pembulatan_orang = round(total_akhir[i] - mentah[i])
        orang.append({
            "nama": nama,
            "pesanan": [{**p, "bagian": round(p["bagian"])} for p in pesanan[i]],
            "subtotal": subtotal[i],
            "ongkir_pajak": bagian_biaya[i],
            "diskon": bagian_diskon[i],
            "pembulatan": pembulatan_orang,
            "total": total_akhir[i],
        })

    return {
        "metode": "per_item",
        "total_tagihan": total_tagihan,
        "jumlah_orang": n,
        "subtotal": subtotal_bulat,
        "ongkir_pajak": ongkir_pajak,
        "diskon": diskon,
        "cara_biaya": cara_biaya,
        "pembulatan": kelipatan,
        "orang": orang,
    }


def susun_pesanan_orang(daftar_item, daftar_nama):
    pesanan = {nama: [] for nama in daftar_nama}
    for item in daftar_item:
        pemesan = item.get("pemesan") or []
        nama_item = str(item.get("nama", "")).strip() or "(tanpa nama)"
        if not pemesan:
            raise ValueError(f"Pilih siapa yang memesan {nama_item}")
        if len(set(pemesan)) != len(pemesan):
            raise ValueError(f"Pemesan {nama_item} tercatat dua kali")
        for nama in pemesan:
            if nama not in pesanan:
                raise ValueError(f"{nama} (pemesan {nama_item}) tidak ada dalam daftar orang")
            pesanan[nama].append({
                "nama": nama_item,
                "harga": item.get("harga"),
                "jumlah": item.get("jumlah", 1),
                "dibagi": len(pemesan),
            })
    return pesanan


# =====================================================================
# Teks tagihan
# =====================================================================

def buat_teks_tagihan(hasil_split, judul=None):
    if not isinstance(hasil_split, dict) or not hasil_split.get("orang"):
        raise ValueError("hasil_split tidak valid, gunakan hasil dari fungsi hitung_split_*")

    baris = [f"*Split Bill - {judul or 'Tagihan Bersama'}*"]
    if hasil_split.get("metode") == "rata":
        baris.append(
            f"Total tagihan {format_rupiah(hasil_split['total_tagihan'])} dibagi rata "
            f"{hasil_split['jumlah_orang']} orang"
        )
    else:
        baris.append(
            f"Total {format_rupiah(hasil_split['total_tagihan'])} | "
            f"{hasil_split['jumlah_orang']} orang | per item"
        )
    baris.append("")

    for o in hasil_split["orang"]:
        baris.append(f"*{o['nama']}*: {format_rupiah(o['total'])}")
        for p in o.get("pesanan", []):
            keterangan = p["nama"]
            if p["jumlah"] > 1:
                keterangan += f" x{p['jumlah']}"
            if p["dibagi"] > 1:
                keterangan += f" (dibagi {p['dibagi']})"
            baris.append(f"  - {keterangan}: {format_rupiah(p['bagian'])}")
        if o.get("pesanan"):
            rumus = f"  Subtotal {format_rupiah(o['subtotal'])}"
            if o.get("ongkir_pajak"):
                rumus += f" + ongkir/pajak {format_rupiah(o['ongkir_pajak'])}"
            if o.get("diskon"):
                rumus += f" - diskon {format_rupiah(o['diskon'])}"
            if o.get("pembulatan"):
                tanda_bulat = "+" if o["pembulatan"] > 0 else "-"
                rumus += f" {tanda_bulat} pembulatan {format_rupiah(abs(o['pembulatan']))}"
            baris.append(rumus)

    if hasil_split.get("metode") == "rata":
        selisih = hasil_split.get("selisih_pembulatan", 0)
        total_bulat = hasil_split.get("total_setelah_pembulatan", hasil_split["total_tagihan"])
        if selisih > 0:
            baris += [
                "",
                f"_Total setelah pembulatan (kelipatan {format_rupiah(hasil_split['pembulatan'])}): "
                f"{format_rupiah(total_bulat)} (selisih +{format_rupiah(selisih)})_",
            ]

    baris += ["", "tf ga lo, jangan ngutang mulu!"]
    return "\n".join(baris)
