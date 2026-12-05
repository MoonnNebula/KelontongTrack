import streamlit as st

from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Riwayat stok", "Seluruh perubahan stok, dari yang terbaru.")
    k.tampilkan_pesan()

    if not riwayat:
        k.kosong("Belum ada riwayat transaksi.")
        return

    kiri, kanan = st.columns(2)

    with kiri:
        jenis = st.selectbox("Jenis transaksi",
                             ["Semua jenis"] + sorted({c["jenis"] for c in riwayat}))
    with kanan:
        kata = st.text_input("Cari kode atau nama barang").strip().casefold()

    # Nomor mengikuti urutan pencatatan asli (1 = paling lama).
    bernomor = list(enumerate(riwayat, start=1))
    tampil = [
        (no, c) for no, c in reversed(bernomor)
        if (jenis == "Semua jenis" or c["jenis"] == jenis)
        and (not kata or kata in c["nama"].casefold() or kata in c["kode"].casefold())
    ]

    k.keterangan(f"Menampilkan {len(tampil)} dari {len(riwayat)} catatan.")

    if not tampil:
        k.kosong("Tidak ada catatan yang cocok.")
        return

    k.tabel_html(
        ["No", "Waktu", "Jenis", "Barang", "Kode", "Jumlah", "Detail", "Stok", "Keterangan"],
        [[no, c["waktu"], c["jenis"], c["nama"], c["kode"], c["jumlah"], c["detail"],
          f"{c['stok_sebelum']} → {c['stok_sesudah']}", c.get("keterangan") or "-"]
         for no, c in tampil],
        rata_kanan=(0, 5),
    )
