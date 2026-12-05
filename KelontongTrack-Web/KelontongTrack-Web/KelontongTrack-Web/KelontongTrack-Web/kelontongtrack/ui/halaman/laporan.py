from ...laporan import hitung_ringkasan
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Laporan persediaan", "Kondisi stok, batch aktif, dan peringatan yang perlu ditindaklanjuti.")
    k.tampilkan_pesan()

    if not data:
        k.kosong("Belum ada data barang.")
        return

    ringkasan = hitung_ringkasan(data)
    k.kartu_ringkasan(ringkasan)

    k.subjudul("Peringatan stok minimum")

    if ringkasan["stok_rendah"]:
        k.tabel_html(
            ["Kode", "Barang", "Stok", "Minimum", "Lokasi"],
            [[b["kode"], b["nama"], f"{b['stok']} unit", b["stok_minimum"], b["lokasi"]]
             for b in ringkasan["stok_rendah"]],
            rata_kanan=(2, 3),
        )
    else:
        k.kosong("Semua stok berada di atas batas minimum.")

    k.subjudul("Peringatan kedaluwarsa")

    if ringkasan["batch_kedaluwarsa"]:
        k.tabel_html(
            ["Barang", "Batch", "Stok", "Kedaluwarsa"],
            [[b["nama"], b["id"], b["jumlah"], b["kedaluwarsa"]]
             for b in ringkasan["batch_kedaluwarsa"]],
            rata_kanan=(2,),
        )
    else:
        k.kosong("Tidak ada batch kedaluwarsa yang masih bersisa.")
