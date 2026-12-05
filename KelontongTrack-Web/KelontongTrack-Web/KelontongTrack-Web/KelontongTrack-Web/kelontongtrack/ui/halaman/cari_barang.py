import streamlit as st

from ...galat import ValidasiError
from ...pencarian import cari_barang
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Cari barang", "Pencarian dengan Linear Search berdasarkan kode atau nama barang.")
    k.tampilkan_pesan()

    with st.form("form_cari"):
        kata_kunci = st.text_input("Kode atau nama barang",
                                   placeholder="Contoh: MKN001 atau indomie")
        kirim = st.form_submit_button("Cari barang", type="primary")

    if not kirim:
        return

    try:
        hasil = cari_barang(data, kata_kunci)
    except ValidasiError as galat:
        st.error(str(galat))
        return

    if not hasil:
        st.warning("Barang tidak ditemukan.")
        return

    st.success(f"Barang ditemukan: {len(hasil)} hasil.")

    for barang in hasil:
        with st.container(border=True):
            k.subjudul(f"{barang['nama']}")
            k.tabel_html(
                ["Kode", "Kategori", "Stok", "Stok min.", "Lokasi", "Status"],
                [[barang["kode"], barang["kategori"], barang["stok"],
                  barang["stok_minimum"], barang["lokasi"], k.status_stok(barang)]],
                rata_kanan=(2, 3),
            )

            if barang["batch"]:
                k.keterangan("Detail batch")
                k.tabel_batch(barang["batch"])
            else:
                k.kosong("Belum ada batch.")
