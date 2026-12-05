"""Pencarian barang dengan Linear Search."""

from .galat import ValidasiError


def cari_barang(data, kata_kunci):
    kata_kunci = (kata_kunci or "").strip().casefold()

    if not kata_kunci:
        raise ValidasiError("Kata kunci tidak boleh kosong.")

    # Linear Search: memeriksa data barang satu per satu.
    ditemukan = []

    for barang in data:
        if (
            kata_kunci == barang["kode"].casefold()
            or kata_kunci in barang["nama"].casefold()
        ):
            ditemukan.append(barang)

    return ditemukan


def cek_stok_minimum(data):
    hasil = []

    for barang in data:
        if barang["stok"] <= barang["stok_minimum"]:
            hasil.append(barang)

    return hasil
