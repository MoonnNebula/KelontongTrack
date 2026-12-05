"""KelontongTrack - titik masuk aplikasi Streamlit.

Jalankan:  streamlit run app.py
"""

import html
import os

import streamlit as st

LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")

try:
    st.set_page_config(
        page_title="KelontongTrack",
        page_icon=LOGO if os.path.exists(LOGO) else "🛒",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:  # jika ikon gagal dimuat, pakai emoji
    st.set_page_config(
        page_title="KelontongTrack",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded",
    )

from kelontongtrack.ui.akses import periksa_akses  # noqa: E402
from kelontongtrack.ui.halaman import (  # noqa: E402
    barang_keluar,
    barang_masuk,
    cari_barang,
    daftar_barang,
    dashboard,
    laporan,
    peta_rak,
    riwayat_stok,
    stok_opname,
    tambah_barang,
    urutan_fefo,
)
from kelontongtrack.ui import komponen  # noqa: E402
from kelontongtrack.ui.konteks import ambil_repo  # noqa: E402
from kelontongtrack.ui.tema import terapkan_tema  # noqa: E402

terapkan_tema()
periksa_akses()

halaman = [
    st.Page(dashboard.tampilkan, title="Dashboard", icon=":material/dashboard:",
            url_path="dashboard", default=True),
    st.Page(tambah_barang.tampilkan, title="Tambah barang", icon=":material/add_box:",
            url_path="tambah-barang"),
    st.Page(daftar_barang.tampilkan, title="Daftar barang", icon=":material/inventory_2:",
            url_path="daftar-barang"),
    st.Page(barang_masuk.tampilkan, title="Barang masuk", icon=":material/move_to_inbox:",
            url_path="barang-masuk"),
    st.Page(barang_keluar.tampilkan, title="Barang keluar", icon=":material/outbox:",
            url_path="barang-keluar"),
    st.Page(cari_barang.tampilkan, title="Cari barang", icon=":material/search:",
            url_path="cari-barang"),
    st.Page(peta_rak.tampilkan, title="Peta rak", icon=":material/grid_view:",
            url_path="peta-rak"),
    st.Page(urutan_fefo.tampilkan, title="Urutkan batch (FEFO)", icon=":material/event_available:",
            url_path="urutan-fefo"),
    st.Page(laporan.tampilkan, title="Laporan persediaan", icon=":material/bar_chart:",
            url_path="laporan"),
    st.Page(riwayat_stok.tampilkan, title="Riwayat stok", icon=":material/history:",
            url_path="riwayat-stok"),
    st.Page(stok_opname.tampilkan, title="Stok opname", icon=":material/fact_check:",
            url_path="stok-opname"),
]

komponen.HALAMAN.update({h.url_path: h for h in halaman})

navigasi = st.navigation(halaman)

repo = ambil_repo()

titik = "kt-titik-ok" if repo.permanen else "kt-titik-waspada"
catatan = (
    ""
    if repo.permanen
    else "<small>Data lokal bisa kembali kosong saat aplikasi di-deploy ulang.</small>"
)
st.sidebar.markdown(
    f'<div class="kt-status"><span class="kt-titik {titik}"></span>'
    f"{html.escape(repo.nama_penyimpanan)}{catatan}</div>",
    unsafe_allow_html=True,
)

navigasi.run()
