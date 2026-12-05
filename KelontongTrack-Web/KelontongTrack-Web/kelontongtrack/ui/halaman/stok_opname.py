import streamlit as st

from ...galat import ValidasiError
from ...persediaan import penyesuaian_stok
from .. import komponen as k
from ..konteks import muat_semua


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman(
        "Stok opname",
        "Masukkan jumlah fisik yang benar untuk setiap batch, sesuai hasil hitung di rak.",
    )
    k.tampilkan_pesan()

    barang = k.pilih_barang(data, "opname")

    if barang is None:
        return

    if not barang["batch"]:
        st.warning("Barang ini belum memiliki batch.")
        return

    n = st.session_state.get("opname_n", 0)

    k.subjudul(f"{barang['nama']} ({barang['kode']})")

    with st.form(f"form_opname_{barang['kode']}_{n}"):
        fisik = {}

        for batch in barang["batch"]:
            tanggal = batch.get("kedaluwarsa") or "Tidak ada"
            st.markdown(
                f"**Batch {batch['id']}**  \n"
                f"Stok program: {batch['jumlah']}  |  Kedaluwarsa: {tanggal}"
            )
            fisik[batch["id"]] = st.number_input(
                f"Jumlah fisik batch {batch['id']}",
                value=batch["jumlah"], step=1,
                key=f"op_{barang['kode']}_{batch['id']}_{batch['jumlah']}_{n}",
            )

        kirim = st.form_submit_button("Simpan hasil opname", type="primary")

    if not kirim:
        return

    try:
        total_fisik, stok_baru, perubahan = penyesuaian_stok(
            repo, data, riwayat, barang, fisik
        )
    except ValidasiError as galat:
        st.error(str(galat))
    else:
        st.session_state["opname_n"] = n + 1
        rincian = "".join(
            f"- Batch {id_batch}: {lama} → {baru}\n"
            for id_batch, lama, baru in perubahan
        ) or "- Tidak ada selisih stok.\n"
        k.kirim_pesan(
            "success",
            "Stok opname selesai.\n\n"
            f"{rincian}\n"
            f"Total stok fisik: {total_fisik}  \n"
            f"Stok terbaru: {stok_baru}",
        )
        st.rerun()
