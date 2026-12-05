import streamlit as st

from ...laporan import hitung_ringkasan
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Dashboard", "Ringkasan persediaan toko kelontong Anda hari ini.")
    k.tampilkan_pesan()

    if not data:
        k.kosong("Belum ada barang. Mulai dari menu Tambah barang.")
        return

    ringkasan = hitung_ringkasan(data)
    k.kartu_ringkasan(ringkasan)

    kiri, kanan = st.columns(2)

    with kiri:
        k.subjudul("Barang di bawah stok minimum")

        if ringkasan["stok_rendah"]:
            k.tabel_html(
                ["Barang", "Stok", "Minimum"],
                [[b["nama"], b["stok"], b["stok_minimum"]]
                 for b in ringkasan["stok_rendah"]],
                rata_kanan=(1, 2),
            )
        else:
            k.kosong("Semua stok berada di atas batas minimum.")

    with kanan:
        k.subjudul("Batch yang sudah kedaluwarsa")

        if ringkasan["batch_kedaluwarsa"]:
            k.tabel_html(
                ["Barang", "Batch", "Stok", "Kedaluwarsa"],
                [[b["nama"], b["id"], b["jumlah"], b["kedaluwarsa"]]
                 for b in ringkasan["batch_kedaluwarsa"]],
                rata_kanan=(2,),
            )
        else:
            k.kosong("Tidak ada batch kedaluwarsa yang masih bersisa.")

    k.subjudul("Aktivitas terakhir")

    if riwayat:
        k.tabel_html(
            ["Waktu", "Jenis", "Barang", "Jumlah", "Stok"],
            [[c["waktu"], c["jenis"], c["nama"], c["jumlah"],
              f"{c['stok_sebelum']} → {c['stok_sesudah']}"]
             for c in reversed(riwayat[-5:])],
            rata_kanan=(3,),
        )
    else:
        k.kosong("Belum ada riwayat transaksi.")
