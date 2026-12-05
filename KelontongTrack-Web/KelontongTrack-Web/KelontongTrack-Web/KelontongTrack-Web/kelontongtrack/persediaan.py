"""Logika pengelolaan persediaan.

Isi fungsi-fungsi ini mengikuti data_barang.py pada program CLI asli.
Perbedaannya hanya pada cara input/output: nilai diterima sebagai parameter
(bukan input()) dan pesan kesalahan dilempar sebagai ValidasiError
(bukan print()), dengan teks pesan yang sama seperti aslinya.
"""

from datetime import date

from .galat import ProdukSudahTerdaftar, ValidasiError
from .konstanta import KATEGORI, STOK_MINIMUM_DEFAULT
from .pengurutan import urutkan_batch_fefo
from .waktu import cap_waktu


# ==========================================
# RIWAYAT
# ==========================================

def catat_riwayat(
    repo,
    riwayat,
    jenis,
    barang,
    jumlah,
    detail,
    stok_sebelum,
    stok_sesudah,
    keterangan=""
):
    catatan = {
        "waktu": cap_waktu(),
        "jenis": jenis,
        "kode": barang["kode"],
        "nama": barang["nama"],
        "jumlah": jumlah,
        "detail": detail,
        "stok_sebelum": stok_sebelum,
        "stok_sesudah": stok_sesudah,
        "keterangan": keterangan
    }

    riwayat.append(catatan)
    repo.simpan_riwayat(riwayat)


# ==========================================
# FUNGSI BANTU
# ==========================================

def cari_indeks(data, kode):
    for indeks, barang in enumerate(data):
        if barang["kode"].casefold() == kode.casefold():
            return indeks

    return -1


def normalisasi_nama(nama):
    """Menyamakan huruf kapital dan spasi berlebih pada nama barang."""
    return " ".join(nama.casefold().split())


def buat_kode_barang(data, kode_kategori):
    nomor_terbesar = 0

    for barang in data:
        kode = barang["kode"]

        if kode.startswith(kode_kategori):
            try:
                nomor = int(kode[len(kode_kategori):])

                if nomor > nomor_terbesar:
                    nomor_terbesar = nomor

            except ValueError:
                continue

    return f"{kode_kategori}{nomor_terbesar + 1:03d}"


def buat_id_batch(barang):
    nomor_terbesar = 0

    for batch in barang["batch"]:
        try:
            nomor = int(batch["id"][1:])

            if nomor > nomor_terbesar:
                nomor_terbesar = nomor

        except (ValueError, KeyError):
            continue

    return f"B{nomor_terbesar + 1:03d}"


def perbarui_total_stok(barang):
    barang["stok"] = sum(
        batch["jumlah"] for batch in barang["batch"]
    )


def validasi_tanggal(tanggal):
    """Padanan input_tanggal_kedaluwarsa: kosong berarti tanpa kedaluwarsa."""
    if tanggal is None:
        return None

    if isinstance(tanggal, date):
        return tanggal.isoformat()

    tanggal = str(tanggal).strip()

    if tanggal == "":
        return None

    try:
        date.fromisoformat(tanggal)
        return tanggal

    except ValueError:
        raise ValidasiError(
            "Format tanggal tidak valid. Contoh: 2026-12-22"
        )


def ke_bilangan_bulat(nilai, pesan):
    """Padanan int(input(...)): menolak nilai yang bukan bilangan bulat."""
    if isinstance(nilai, bool) or nilai is None:
        raise ValidasiError(pesan)

    if isinstance(nilai, float) and not nilai.is_integer():
        raise ValidasiError(pesan)

    try:
        return int(nilai)
    except (TypeError, ValueError):
        raise ValidasiError(pesan)


def filter_barang(data, kata_kunci):
    """Padanan pilih_barang: cocok jika kode sama persis atau nama memuat kata kunci."""
    kata_kunci = (kata_kunci or "").strip().casefold()

    return [
        barang for barang in data
        if kata_kunci == barang["kode"].casefold()
        or kata_kunci in barang["nama"].casefold()
    ]


def batch_aktif_fefo(barang):
    """Batch stok lebih dari 0 dengan urutan prioritas FEFO (Insertion Sort)."""
    batch_aktif = [
        batch for batch in barang["batch"]
        if batch["jumlah"] > 0
    ]

    return urutkan_batch_fefo(batch_aktif)


# ==========================================
# TAMBAH BARANG
# ==========================================

def tambah_barang(
    repo,
    data,
    riwayat,
    nama,
    pilihan_kategori,
    harga,
    stok_awal,
    lokasi,
    tanggal=None
):
    nama = (nama or "").strip()

    if not nama:
        raise ValidasiError("Nama barang tidak boleh kosong.")

    # Cegah produk yang sama terdaftar lebih dari satu kali.
    nama_normal = normalisasi_nama(nama)

    for barang_terdaftar in data:
        if normalisasi_nama(barang_terdaftar["nama"]) == nama_normal:
            raise ProdukSudahTerdaftar(barang_terdaftar)

    pilihan = str(pilihan_kategori).strip()

    if pilihan not in KATEGORI:
        raise ValidasiError("Kategori tidak valid.")

    nama_kategori, kode_kategori = KATEGORI[pilihan]

    harga = ke_bilangan_bulat(harga, "Harga dan stok harus berupa angka.")

    if harga < 0:
        raise ValidasiError("Harga tidak boleh negatif.")

    stok_awal = ke_bilangan_bulat(
        stok_awal, "Harga dan stok harus berupa angka."
    )

    if stok_awal < 0:
        raise ValidasiError("Stok tidak boleh negatif.")

    lokasi = (lokasi or "").strip()

    if not lokasi:
        raise ValidasiError("Lokasi rak tidak boleh kosong.")

    # Tanggal kedaluwarsa hanya diminta jika ada stok awal.
    tanggal_valid = None

    if stok_awal > 0:
        tanggal_valid = validasi_tanggal(tanggal)

    kode = buat_kode_barang(data, kode_kategori)

    barang = {
        "kode": kode,
        "nama": nama,
        "kategori": nama_kategori,
        "harga": harga,
        "stok": stok_awal,
        "stok_minimum": STOK_MINIMUM_DEFAULT,
        "lokasi": lokasi,
        "batch": []
    }

    if stok_awal > 0:
        barang["batch"].append({
            "id": "B001",
            "jumlah": stok_awal,
            "kedaluwarsa": tanggal_valid
        })

    data.append(barang)
    repo.simpan_data(data)

    if stok_awal > 0:
        catat_riwayat(
            repo,
            riwayat,
            "Tambah Barang",
            barang,
            stok_awal,
            "Batch B001",
            0,
            stok_awal,
            "Stok awal barang"
        )

    return barang


# ==========================================
# BARANG MASUK
# ==========================================

def barang_masuk(repo, data, riwayat, barang, jumlah, tanggal=None):
    jumlah = ke_bilangan_bulat(jumlah, "Jumlah harus berupa angka.")

    if jumlah <= 0:
        raise ValidasiError("Jumlah harus lebih dari nol.")

    tanggal = validasi_tanggal(tanggal)

    stok_sebelum = barang["stok"]

    # Cari batch dengan tanggal kedaluwarsa yang sama.
    batch_sama = None

    for batch in barang["batch"]:
        if batch.get("kedaluwarsa") == tanggal:
            batch_sama = batch
            break

    if batch_sama is not None:
        batch_sama["jumlah"] += jumlah
        id_batch = batch_sama["id"]

        detail = f"Stok digabung ke {id_batch}"

    else:
        id_batch = buat_id_batch(barang)

        barang["batch"].append({
            "id": id_batch,
            "jumlah": jumlah,
            "kedaluwarsa": tanggal
        })

        detail = f"Batch baru {id_batch}"

    perbarui_total_stok(barang)
    repo.simpan_data(data)

    catat_riwayat(
        repo,
        riwayat,
        "Barang Masuk",
        barang,
        jumlah,
        detail,
        stok_sebelum,
        barang["stok"],
        "Penambahan persediaan"
    )

    return id_batch, detail


# ==========================================
# BARANG KELUAR BERDASARKAN BATCH AKTUAL
# ==========================================

def barang_keluar(repo, data, riwayat, barang, id_batch, jumlah):
    if not batch_aktif_fefo(barang):
        raise ValidasiError("Tidak ada stok yang tersedia.")

    # Ambil referensi batch asli, bukan salinan hasil pengurutan.
    batch_asli = next(
        (
            batch for batch in barang["batch"]
            if batch["id"] == id_batch and batch["jumlah"] > 0
        ),
        None
    )

    if batch_asli is None:
        raise ValidasiError("Nomor batch tidak tersedia.")

    jumlah = ke_bilangan_bulat(jumlah, "Jumlah harus berupa angka.")

    if jumlah <= 0:
        raise ValidasiError("Jumlah harus lebih dari nol.")

    if jumlah > batch_asli["jumlah"]:
        raise ValidasiError("Jumlah melebihi stok batch yang tersedia.")

    stok_sebelum = barang["stok"]

    batch_asli["jumlah"] -= jumlah

    perbarui_total_stok(barang)
    repo.simpan_data(data)

    catat_riwayat(
        repo,
        riwayat,
        "Barang Keluar",
        barang,
        jumlah,
        f"Batch {batch_asli['id']}",
        stok_sebelum,
        barang["stok"]
    )

    return batch_asli["id"]


# ==========================================
# STOK OPNAME / PENYESUAIAN STOK FISIK
# ==========================================

def penyesuaian_stok(repo, data, riwayat, barang, stok_fisik_per_batch):
    """stok_fisik_per_batch: {id_batch: jumlah_fisik}.

    Semua isian divalidasi lebih dulu, baru diterapkan. Dengan begitu isian yang
    salah pada satu batch tidak meninggalkan perubahan setengah jadi.
    """
    if not barang["batch"]:
        raise ValidasiError("Barang ini belum memiliki batch.")

    nilai_fisik = {}

    for batch in barang["batch"]:
        mentah = stok_fisik_per_batch.get(batch["id"])

        stok_fisik = ke_bilangan_bulat(mentah, "Masukkan angka yang benar.")

        if stok_fisik < 0:
            raise ValidasiError("Stok tidak boleh negatif.")

        nilai_fisik[batch["id"]] = stok_fisik

    stok_sebelum = barang["stok"]
    total_fisik = 0
    perubahan = []

    for batch in barang["batch"]:
        stok_fisik = nilai_fisik[batch["id"]]

        stok_lama = batch["jumlah"]
        selisih = stok_fisik - stok_lama

        batch["jumlah"] = stok_fisik
        total_fisik += stok_fisik

        if selisih != 0:
            jenis = (
                "Penyesuaian Stok - Bertambah"
                if selisih > 0
                else "Penyesuaian Stok - Berkurang"
            )

            catat_riwayat(
                repo,
                riwayat,
                jenis,
                barang,
                abs(selisih),
                f"Batch {batch['id']}",
                stok_sebelum,
                stok_sebelum + selisih,
                f"Stok program {stok_lama}, stok fisik {stok_fisik}"
            )

            perubahan.append((batch["id"], stok_lama, stok_fisik))
            stok_sebelum += selisih

    perbarui_total_stok(barang)
    repo.simpan_data(data)

    return total_fisik, barang["stok"], perubahan
