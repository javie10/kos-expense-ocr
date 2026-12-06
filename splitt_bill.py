
import math

def format_rupiah(angka):
    """25000 -> 'Rp 25.000'"""
    angka = int(angka)
    tanda = "-" if angka < 0 else ""
    return tanda + "Rp " + f"{abs(angka):,}".replace(",", ".")

def perse_nominal(nilai,default=0):
        if nilai is None:
            return default
        if isinstance(nilai,(int,float)) and not isinstance(nilai,bool):
            return int(nilai)
        teks = str(nilai).strip().lower().replace("rp","").strip()
        if not teks:
            return default
        angka_str = teks.replace(".","").replace(",","")
        if not angka_str.isdigit():
            raise ValueError(f"Nominal {nilai} Tidak Valid! Masukin angka saja, misal 20.000")
        return int(angka_str)

def _cek_bilangan(nilai, nama_field, minimal=0):
    if nilai is None:
        raise ValueError(f"{nama_field} harus diisi")
    if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
        raise ValueError(f"{nama_field} harus berupa angka")
    if isinstance(nilai, float) and not math.isfinite(nilai):
        raise ValueError(f"{nama_field} tidak valid")
    if nilai != int(nilai):
        raise ValueError(f"{nama_field} harus berupa bilangan bulat (tanpa koma)")
    if nilai < minimal:
        raise ValueError(f"{nama_field} tidak boleh kurang dari {minimal}")
    return int(nilai)


def _bulatkan_dan_sesuaikan(nilai_mentah, total, kelipatan):
    nilai = [round(v, 6) for v in nilai_mentah]  # buang galat desimal kecil
    hasil = [math.floor(v / kelipatan) * kelipatan for v in nilai]
    sisa = total - sum(hasil)
    if sisa < 0:
        raise ValueError("Terjadi kesalahan pembulatan, periksa kembali data")

    # urutkan orang dari pecahan terbesar; yang bernilai 0 tidak ikut dapat sisa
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
            raise ValueError(f"Item {nama_item} dibagi {dibagi} orang, "
                             f"padahal hanya ada {jumlah_orang} orang")
        hasil.append({"nama": nama_item, "harga": harga, "jumlah": jumlah,
                      "dibagi": dibagi, "bagian": harga * jumlah / dibagi})
    return hasil


# =====================================================================
# 1. Split bagi rata
# =====================================================================

def hitung_split_rata(total_harga, jumlah_orang, nama_orang=None, pembulatan=100):
    total = _cek_bilangan(total_harga, "Total harga", minimal=1)
    n = _cek_bilangan(jumlah_orang, "Jumlah orang", minimal=1)
    kelipatan = _cek_bilangan(pembulatan, "Pembulatan", minimal=1)

    if nama_orang is None:
        nama_orang = [f"Orang {i}" for i in range(1, n + 1)]
    elif len(nama_orang) != n:
        raise ValueError("Jumlah nama harus sama dengan jumlah orang")

    # bagian mentah setiap orang, lalu dibulatkan + disesuaikan agar jumlah pas
    per_orang = _bulatkan_dan_sesuaikan([total / n] * n, total, kelipatan)
    nominal = math.floor(total / n / kelipatan + 0.5) * kelipatan  # pembulatan biasa

    return {
        "metode": "rata",
        "total_tagihan": total,
        "jumlah_orang": n,
        "nominal_per_orang": nominal,                # nominal "standar" per orang
        "selisih_pembulatan": total - nominal * n,   # sisa yang sudah disebar ke sebagian orang
        "pembulatan": kelipatan,
        "orang": [{"nama": nama, "total": t} for nama, t in zip(nama_orang, per_orang)],
    }


# =====================================================================
# 2. Split per item
# =====================================================================

def hitung_split_per_item(dict_pesanan_orang, ongkir_pajak=0, diskon=0,
                          pembulatan=100, cara_biaya="proporsional"):
    ongkir_pajak = _cek_bilangan(ongkir_pajak, "Ongkir/pajak", minimal=0)
    diskon = _cek_bilangan(diskon, "Diskon", minimal=0)
    kelipatan = _cek_bilangan(pembulatan, "Pembulatan", minimal=1)
    if cara_biaya not in ("proporsional", "merata"):
        raise ValueError('cara_biaya harus "proporsional" atau "merata"')

    # --- 1. Validasi orang & pesanan ---
    if not isinstance(dict_pesanan_orang, dict) or not dict_pesanan_orang:
        raise ValueError("Belum ada orang yang dimasukkan")
    daftar_nama = list(dict_pesanan_orang)
    n = len(daftar_nama)

    pesanan = []   # daftar pesanan tiap orang (urutan sama dengan daftar_nama)
    for nama in daftar_nama:
        if not isinstance(nama, str) or not nama.strip():
            raise ValueError("Nama orang tidak boleh kosong")
        pesanan.append(_rapikan_pesanan(nama, dict_pesanan_orang[nama], n))

    # --- 2. Subtotal tiap orang & total tagihan ---
    subtotal_mentah = [sum(p["bagian"] for p in daftar) for daftar in pesanan]
    total_subtotal = sum(subtotal_mentah)
    if total_subtotal <= 0:
        raise ValueError("Belum ada pesanan yang dimasukkan")
    subtotal_bulat = round(total_subtotal)
    if diskon > subtotal_bulat + ongkir_pajak:
        raise ValueError("Diskon tidak boleh melebihi total tagihan")
    total_tagihan = subtotal_bulat + ongkir_pajak - diskon

    # --- 3. Porsi ongkir/pajak & diskon tiap orang ---
    if cara_biaya == "proporsional":
        porsi = [s / total_subtotal for s in subtotal_mentah]   # contoh: 0.4 = 40%
    else:
        porsi = [1 / n] * n

    # total mentah = subtotal + bagian ongkir/pajak - bagian diskon
    mentah = [s + (ongkir_pajak - diskon) * p for s, p in zip(subtotal_mentah, porsi)]
    if any(m < 0 for m in mentah):
        raise ValueError("Diskon terlalu besar jika dibagi merata, gunakan cara_biaya='proporsional'")

    # --- 4. Pembulatan, lalu pastikan jumlah semua orang = total tagihan ---
    total_akhir = _bulatkan_dan_sesuaikan(mentah, total_tagihan, kelipatan)
    # rincian ditampilkan dalam rupiah bulat, jumlahnya juga dibuat pas
    subtotal = _bulatkan_dan_sesuaikan(subtotal_mentah, subtotal_bulat, 1)
    bagian_biaya = _bulatkan_dan_sesuaikan([ongkir_pajak * p for p in porsi], ongkir_pajak, 1)
    bagian_diskon = _bulatkan_dan_sesuaikan([diskon * p for p in porsi], diskon, 1)

    orang = []
    for i, nama in enumerate(daftar_nama):
        sebelum_pembulatan = subtotal[i] + bagian_biaya[i] - bagian_diskon[i]
        orang.append({
            "nama": nama,
            "pesanan": [{**p, "bagian": round(p["bagian"])} for p in pesanan[i]],
            "subtotal": subtotal[i],
            "ongkir_pajak": bagian_biaya[i],
            "diskon": bagian_diskon[i],
            "pembulatan": total_akhir[i] - sebelum_pembulatan,  # penyesuaian (+/-)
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
        nama_item = item.get("nama", "(tanpa nama)")
        if not pemesan:
            raise ValueError(f"Pilih siapa yang memesan {nama_item}")
        if len(set(pemesan)) != len(pemesan):
            raise ValueError(f"Pemesan {nama_item} tercatat dua kali")
        for nama in pemesan:
            if nama not in pesanan:
                raise ValueError(f"{nama} (pemesan {nama_item}) tidak ada dalam daftar orang")
            pesanan[nama].append({"nama": nama_item, "harga": item.get("harga"),
                                  "jumlah": item.get("jumlah", 1), "dibagi": len(pemesan)})
    return pesanan


# =====================================================================
# 3. Teks tagihan untuk WhatsApp
# =====================================================================

def buat_teks_tagihan(hasil_split, judul=None):
    """Ubah hasil hitung_split_rata / hitung_split_per_item menjadi teks siap kirim.
    Memakai format WhatsApp: *tebal* dan _miring_."""
    if not isinstance(hasil_split, dict) or not hasil_split.get("orang"):
        raise ValueError("hasil_split tidak valid, gunakan hasil dari fungsi hitung_split_*")

    baris = [f"*Split Bill - {judul or 'Tagihan Bersama'}*"]
    if hasil_split.get("metode") == "rata":
        baris.append(f"Total {format_rupiah(hasil_split['total_tagihan'])} dibagi rata "
                     f"{hasil_split['jumlah_orang']} orang")
    else:
        baris.append(f"Total {format_rupiah(hasil_split['total_tagihan'])} | "
                     f"{hasil_split['jumlah_orang']} orang | per item")
    baris.append("")

    ada_penyesuaian = False
    for o in hasil_split["orang"]:
        baris.append(f"*{o['nama']}*: {format_rupiah(o['total'])}")
        for p in o.get("pesanan", []):                      # rincian item (split per item)
            keterangan = p["nama"]
            if p["jumlah"] > 1:
                keterangan += f" x{p['jumlah']}"
            if p["dibagi"] > 1:
                keterangan += f" (dibagi {p['dibagi']})"
            baris.append(f"  - {keterangan}: {format_rupiah(p['bagian'])}")
        if o.get("pesanan"):                                 # rumus ringkas per orang
            rumus = f"  Subtotal {format_rupiah(o['subtotal'])}"
            if o.get("ongkir_pajak"):
                rumus += f" + ongkir/pajak {format_rupiah(o['ongkir_pajak'])}"
            if o.get("diskon"):
                rumus += f" - diskon {format_rupiah(o['diskon'])}"
            if o.get("pembulatan"):
                rumus += f" {'+' if o['pembulatan'] > 0 else '-'} pembulatan {format_rupiah(abs(o['pembulatan']))}"
            baris.append(rumus)
        elif hasil_split.get("metode") == "rata" and o["total"] != hasil_split["nominal_per_orang"]:
            ada_penyesuaian = True

    if ada_penyesuaian:
        baris += ["", "_Ada selisih nih pembulatan, sudah disesuaikan agar total pas yaaa._"]
    baris += ["", "tf ga lo, jangan ngutang mulu!"]
    return "\n".join(baris)
