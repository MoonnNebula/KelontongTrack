import streamlit as st

from ...galat import ValidasiError
from ...pengurutan import urutkan_batch_fefo
from ...persediaan import barang_masuk
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Barang masuk", "Catat penambahan stok. Tanggal kedaluwarsa yang sama digabung ke batch yang ada.")
    k.tampilkan_pesan()

    barang = k.pilih_barang(data, "masuk")

    if barang is None:
        return

    n = st.session_state.get("masuk_n", 0)

    k.keterangan("Kosongkan tanggal kedaluwarsa jika barang tidak memiliki tanggal kedaluwarsa.")

    with st.form(f"form_masuk_{n}"):
        jumlah = st.number_input("Jumlah barang masuk", value=1, step=1,
                                 key=f"ms_jumlah_{n}")
        tanggal = st.date_input(
            "Tanggal kedaluwarsa (opsional)", value=None,
            format="YYYY-MM-DD", key=f"ms_tanggal_{n}",
        )
        kirim = st.form_submit_button("Catat barang masuk", type="primary")

    k.subjudul(f"Batch saat ini: {barang['nama']}")

    if barang["batch"]:
        k.tabel_batch(urutkan_batch_fefo(barang["batch"]))
    else:
        k.kosong("Belum ada batch.")

    if not kirim:
        return

    try:
        id_batch, detail = barang_masuk(
            repo, data, riwayat, barang, jumlah, k.tanggal_ke_teks(tanggal)
        )
    except ValidasiError as galat:
        st.error(str(galat))
    else:
        st.session_state["masuk_n"] = n + 1
        k.kirim_pesan(
            "success",
            "Barang masuk berhasil dicatat.\n\n"
            f"Batch: {id_batch} ({detail})  \n"
            f"Stok barang: {barang['stok']}",
        )
        st.rerun()
