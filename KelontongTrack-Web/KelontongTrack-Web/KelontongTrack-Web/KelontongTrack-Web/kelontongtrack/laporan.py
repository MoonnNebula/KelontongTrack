"""Laporan persediaan (angka sama dengan versi CLI)."""

from .waktu import sudah_kedaluwarsa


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
