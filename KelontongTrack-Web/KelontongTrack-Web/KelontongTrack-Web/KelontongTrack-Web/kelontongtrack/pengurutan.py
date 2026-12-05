"""Pengurutan batch berdasarkan prinsip FEFO (First Expired, First Out)."""

from .waktu import sudah_kedaluwarsa  # noqa: F401  (dipakai oleh tampilan)


def urutkan_batch_fefo(batch):
    # Insertion Sort berdasarkan tanggal kedaluwarsa.
    # Batch tanpa tanggal kedaluwarsa ditempatkan paling akhir.

    hasil = [b.copy() for b in batch]

    def kunci(item):
        tanggal = item.get("kedaluwarsa")

        return (
            tanggal is None,
            tanggal or "9999-12-31",
            item["id"]
        )

    for i in range(1, len(hasil)):
        kunci_sisip = hasil[i]
        j = i - 1

        while j >= 0 and kunci(hasil[j]) > kunci(kunci_sisip):
            hasil[j + 1] = hasil[j]
            j -= 1

        hasil[j + 1] = kunci_sisip

    return hasil


def kelompok_fefo(data):
    """Prioritas FEFO per barang (padanan tampilkan_fefo versi CLI).

    Mengembalikan daftar (barang, batch_terurut) hanya untuk barang
    yang masih memiliki batch dengan stok > 0.
    """
    hasil_akhir = []

    for barang in data:
        batch_aktif = [
            b for b in barang["batch"]
            if b["jumlah"] > 0
        ]

        if not batch_aktif:
            continue

        hasil_akhir.append((barang, urutkan_batch_fefo(batch_aktif)))

    return hasil_akhir
