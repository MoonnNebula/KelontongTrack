"""Akses konfigurasi, penyimpanan, dan data untuk halaman-halaman."""

import os

import streamlit as st

from ..galat import PenyimpananError
from ..penyimpanan import buat_repositori

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOLDER_DATA = os.environ.get("KELONTONGTRACK_DATA_DIR", os.path.join(AKAR, "data"))
FOLDER_AWAL = os.path.join(AKAR, "data")


def ambil_rahasia(bagian, nama):
    """Baca nilai dari st.secrets, lalu dari variabel lingkungan. None jika tidak ada."""
    try:
        nilai = st.secrets[bagian][nama]
        if nilai:
            return str(nilai)
    except Exception:
        pass

    return os.environ.get(f"{bagian}_{nama}".upper()) or None


@st.cache_resource(show_spinner=False)
def ambil_repo():
    return buat_repositori(
        folder_data=FOLDER_DATA,
        folder_awal=FOLDER_AWAL,
        supabase_url=ambil_rahasia("supabase", "url"),
        supabase_kunci=ambil_rahasia("supabase", "key"),
    )


def muat_semua():
    """Muat repositori, data barang, dan riwayat. Hentikan halaman jika gagal."""
    repo = ambil_repo()

    try:
        return repo, repo.muat_data(), repo.muat_riwayat()
    except PenyimpananError as galat:
        st.error(f"Data tidak dapat dimuat. {galat}")
        st.stop()
