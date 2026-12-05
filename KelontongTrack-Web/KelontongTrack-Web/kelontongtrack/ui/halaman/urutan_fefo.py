from ...pengurutan import kelompok_fefo
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman(
        "Urutkan batch (FEFO)",
        "Batch diurutkan dengan Insertion Sort berdasarkan tanggal kedaluwarsa. "
        "Batch tanpa tanggal berada paling akhir.",
    )
    k.tampilkan_pesan()

    if not data:
        k.kosong("Belum ada data barang.")
        return

    kelompok = kelompok_fefo(data)

    if not kelompok:
        k.kosong("Belum ada stok pada batch mana pun.")
        return

    for barang, batch_urut in kelompok:
        k.subjudul(f"{barang['nama']} ({barang['kode']})")
        k.tabel_batch(batch_urut)
