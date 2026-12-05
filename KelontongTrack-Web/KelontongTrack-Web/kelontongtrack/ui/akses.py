"""Kata sandi opsional. Aktif hanya jika [auth] password diisi di secrets."""

import hmac

import streamlit as st

from .konteks import ambil_rahasia


def periksa_akses():
    sandi = ambil_rahasia("auth", "password")

    if not sandi or st.session_state.get("_masuk"):
        return

    st.markdown("## KelontongTrack")
    st.caption("Masukkan kata sandi untuk membuka aplikasi.")

    with st.form("form_masuk"):
        isian = st.text_input("Kata sandi", type="password")
        kirim = st.form_submit_button("Masuk", type="primary")

    if kirim:
        if hmac.compare_digest(isian.encode(), sandi.encode()):
            st.session_state["_masuk"] = True
            st.rerun()
        else:
            st.error("Kata sandi salah.")

    st.stop()
