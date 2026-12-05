import streamlit as st

from ...pengurutan import urutkan_batch_fefo
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Daftar barang", "Seluruh barang beserta batch yang diurutkan menurut FEFO.")
    k.tampilkan_pesan()

    if not data:
        k.kosong("Belum ada barang yang terdaftar.")
        return

    kategori = sorted({b["kategori"] for b in data})
    pilihan = st.selectbox("Kategori", ["Semua kategori"] + kategori)

    tampil = [b for b in data if pilihan == "Semua kategori" or b["kategori"] == pilihan]

    k.tabel_html(
        ["No", "Kode", "Nama", "Kategori", "Harga", "Stok", "Stok min.", "Lokasi", "Status"],
        [[no, b["kode"], b["nama"], b["kategori"], k.rupiah(b["harga"]),
          b["stok"], b["stok_minimum"], b["lokasi"], k.status_stok(b)]
         for no, b in enumerate(tampil, start=1)],
        rata_kanan=(0, 4, 5, 6),
    )

    k.subjudul("Daftar batch per barang")
    k.keterangan("Batch diurutkan dengan Insertion Sort: yang paling cepat kedaluwarsa berada di atas.")

    for b in tampil:
        with st.expander(f"{b['kode']} - {b['nama']}  |  Stok: {b['stok']}  |  Rak {b['lokasi']}"):
            if not b["batch"]:
                k.kosong("Belum ada batch.")
            else:
                k.tabel_batch(urutkan_batch_fefo(b["batch"]))
