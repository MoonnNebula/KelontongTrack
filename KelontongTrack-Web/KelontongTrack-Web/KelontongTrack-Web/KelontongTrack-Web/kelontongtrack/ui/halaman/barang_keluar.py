import streamlit as st

from ...galat import ValidasiError
from ...persediaan import barang_keluar, batch_aktif_fefo
from .. import komponen as k
from ..konteks import muat_semua


def _label_batch(nomor, batch):
    tanggal = batch.get("kedaluwarsa") or "Tidak ada"
    status = "  [SUDAH KEDALUWARSA]" if k.sudah_kedaluwarsa(batch.get("kedaluwarsa")) else ""

    return f"{nomor}. {batch['id']} | Stok: {batch['jumlah']} | Kedaluwarsa: {tanggal}{status}"


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Barang keluar", "Pilih batch yang benar-benar berkurang. Urutan mengikuti prioritas FEFO.")
    k.tampilkan_pesan()

    barang = k.pilih_barang(data, "keluar")

    if barang is None:
        return

    batch_urut = batch_aktif_fefo(barang)

    if not batch_urut:
        st.warning("Tidak ada stok yang tersedia.")
        return

    k.subjudul("Batch tersedia (prioritas FEFO)")
    k.tabel_batch(batch_urut)

    n = st.session_state.get("keluar_n", 0)
    nomor_per_id = {b["id"]: nomor for nomor, b in enumerate(batch_urut, start=1)}
    batch_per_id = {b["id"]: b for b in batch_urut}

    id_batch = st.selectbox(
        "Batch yang dikurangi",
        options=[b["id"] for b in batch_urut],
        format_func=lambda i: _label_batch(nomor_per_id[i], batch_per_id[i]),
        key=f"kl_batch_{barang['kode']}_{n}",
    )

    with st.form(f"form_keluar_{n}"):
        jumlah = st.number_input("Jumlah barang keluar", value=1, step=1,
                                 key=f"kl_jumlah_{barang['kode']}_{id_batch}_{n}")
        kirim = st.form_submit_button("Catat barang keluar", type="primary")

    if not kirim:
        return

    try:
        dikurangi = barang_keluar(repo, data, riwayat, barang, id_batch, jumlah)
    except ValidasiError as galat:
        st.error(str(galat))
    else:
        st.session_state["keluar_n"] = n + 1
        k.kirim_pesan(
            "success",
            "Barang keluar berhasil dicatat.\n\n"
            f"Batch yang dikurangi: {dikurangi}  \n"
            f"Jumlah keluar: {int(jumlah)}  \n"
            f"Stok tersisa: {barang['stok']}",
        )
        st.rerun()
