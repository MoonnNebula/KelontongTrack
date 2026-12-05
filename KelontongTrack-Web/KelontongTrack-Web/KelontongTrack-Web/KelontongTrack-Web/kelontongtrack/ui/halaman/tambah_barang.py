import streamlit as st

from ...galat import ProdukSudahTerdaftar, ValidasiError
from ...konstanta import KATEGORI
from ...persediaan import tambah_barang
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Tambah barang", "Daftarkan produk baru beserta stok awal dan lokasi raknya.")
    k.tampilkan_pesan()

    # Nomor formulir naik setelah berhasil menyimpan, sehingga isian kembali kosong.
    n = st.session_state.get("tambah_n", 0)

    k.keterangan("Tanggal kedaluwarsa hanya dipakai jika stok awal lebih dari 0. Kosongkan jika tidak ada.")

    with st.form(f"form_tambah_{n}"):
        nama = st.text_input("Nama barang dan varian", key=f"tb_nama_{n}",
                             placeholder="Contoh: Indomie Goreng")

        kiri, kanan = st.columns(2)

        with kiri:
            kategori = st.selectbox(
                "Kategori",
                options=list(KATEGORI.keys()),
                format_func=lambda kode: KATEGORI[kode][0],
                key=f"tb_kategori_{n}",
            )
            stok_awal = st.number_input("Jumlah stok awal", value=0, step=1,
                                        key=f"tb_stok_{n}")
            lokasi = st.text_input("Lokasi rak", key=f"tb_lokasi_{n}",
                                   placeholder="Contoh: A1")

        with kanan:
            harga = st.number_input("Harga barang (Rp)", value=0, step=500,
                                    key=f"tb_harga_{n}")
            tanggal = st.date_input(
                "Tanggal kedaluwarsa (opsional)", value=None,
                format="YYYY-MM-DD", key=f"tb_tanggal_{n}",
            )

        kirim = st.form_submit_button("Simpan barang", type="primary")

    if not kirim:
        return

    try:
        barang = tambah_barang(
            repo, data, riwayat,
            nama, kategori, harga, stok_awal, lokasi, k.tanggal_ke_teks(tanggal),
        )
    except ProdukSudahTerdaftar as galat:
        b = galat.barang
        st.warning(
            f"**{galat}**\n\n"
            f"Nama barang: {b['nama']}  \n"
            f"Kode barang: {b['kode']}  \n"
            f"Stok saat ini: {b['stok']}\n\n"
            "Gunakan menu Barang masuk untuk menambahkan stok produk ini."
        )
    except ValidasiError as galat:
        st.error(str(galat))
    else:
        st.session_state["tambah_n"] = n + 1
        k.kirim_pesan(
            "success",
            "Barang berhasil ditambahkan!\n\n"
            f"Kode barang: {barang['kode']}  \n"
            f"Nama barang: {barang['nama']}  \n"
            f"Kategori: {barang['kategori']}",
        )
        st.rerun()
