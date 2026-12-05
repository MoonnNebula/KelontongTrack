"""Laporan persediaan (angka sama dengan versi CLI)."""

from datetime import date

from .pengurutan import urutkan_batch_fefo
from .waktu import hari_ini, sudah_kedaluwarsa


def hitung_ringkasan(data):
    total_barang = len(data)

    total_stok = sum(
        barang["stok"] for barang in data
    )

    stok_rendah = [
        barang for barang in data
        if barang["stok"] <= barang["stok_minimum"]
    ]

    total_batch = 0
    batch_kedaluwarsa = []
    total_stok_kedaluwarsa = 0

    for barang in data:
        for batch in barang["batch"]:
            if batch["jumlah"] <= 0:
                continue

            total_batch += 1

            if sudah_kedaluwarsa(batch.get("kedaluwarsa")):
                total_stok_kedaluwarsa += batch["jumlah"]
                batch_kedaluwarsa.append({
                    "nama": barang["nama"],
                    "kode": barang["kode"],
                    "id": batch["id"],
                    "jumlah": batch["jumlah"],
                    "kedaluwarsa": batch["kedaluwarsa"],
                })

    return {
        "total_barang": total_barang,
        "total_stok": total_stok,
        "total_batch": total_batch,
        "jumlah_stok_rendah": len(stok_rendah),
        "total_batch_kedaluwarsa": len(batch_kedaluwarsa),
        "total_stok_kedaluwarsa": total_stok_kedaluwarsa,
        "stok_rendah": stok_rendah,
        "batch_kedaluwarsa": batch_kedaluwarsa,
    }


def batch_terdekat_kedaluwarsa(data, batas=5):
    """Batch bertanggal dengan stok > 0 yang paling cepat kedaluwarsa (urutan FEFO).

    Pengurutan memakai Insertion Sort yang sama dengan menu Urutkan batch.
    """
    semua = []

    for barang in data:
        for batch in barang["batch"]:
            if batch["jumlah"] > 0 and batch.get("kedaluwarsa"):
                semua.append({
                    "id": batch["id"],
                    "jumlah": batch["jumlah"],
                    "kedaluwarsa": batch["kedaluwarsa"],
                    "nama": barang["nama"],
                    "kode": barang["kode"],
                })

    hari = hari_ini()
    hasil = []

    for batch in urutkan_batch_fefo(semua)[:batas]:
        batch["sisa_hari"] = (date.fromisoformat(batch["kedaluwarsa"]) - hari).days
        hasil.append(batch)

    return hasil


def stok_per_kategori(data):
    """[(kategori, total_stok, jumlah_jenis)], dari stok terbanyak."""
    kelompok = {}

    for barang in data:
        total, jenis = kelompok.get(barang["kategori"], (0, 0))
        kelompok[barang["kategori"]] = (total + barang["stok"], jenis + 1)

    return sorted(
        [(nama, total, jenis) for nama, (total, jenis) in kelompok.items()],
        key=lambda x: (-x[1], x[0]),
    )
