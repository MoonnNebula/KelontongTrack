"""Komponen tampilan yang dipakai ulang oleh semua halaman."""

import html

import streamlit as st

from ..persediaan import filter_barang
from ..waktu import sudah_kedaluwarsa


class Mentah(str):
    """Penanda HTML yang sudah aman (tidak di-escape lagi)."""


def html_aman(isi):
    st.markdown(isi, unsafe_allow_html=True)


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


# ---------- Teks dan pesan ----------

def judul_halaman(judul, keterangan=""):
    sub = f"<p>{html.escape(keterangan)}</p>" if keterangan else ""
    html_aman(f'<div class="kt-judul"><h1>{html.escape(judul)}</h1>{sub}</div>')


def subjudul(teks):
    html_aman(f'<div class="kt-subjudul">{html.escape(teks)}</div>')


def keterangan(teks):
    html_aman(f'<div class="kt-info">{html.escape(teks)}</div>')


def kosong(pesan):
    html_aman(f'<div class="kt-kosong">{html.escape(pesan)}</div>')


def kirim_pesan(jenis, teks):
    """Simpan pesan agar tampil setelah halaman dimuat ulang."""
    st.session_state["_pesan"] = (jenis, teks)


def tampilkan_pesan():
    pesan = st.session_state.pop("_pesan", None)

    if pesan:
        jenis, teks = pesan
        {
            "success": st.success,
            "error": st.error,
            "warning": st.warning,
            "info": st.info,
        }[jenis](teks)


# ---------- Kartu ----------

def kartu_ringkasan(ringkasan):
    r = ringkasan
    kartu = [
        ("Jenis barang", r["total_barang"], "terdaftar", False),
        ("Total seluruh stok", r["total_stok"], "unit di semua batch", False),
        ("Batch aktif", r["total_batch"], "batch dengan stok", False),
        ("Stok minimum", r["jumlah_stok_rendah"], "barang perlu diisi ulang",
         r["jumlah_stok_rendah"] > 0),
        ("Batch kedaluwarsa", r["total_batch_kedaluwarsa"], "masih ada stok",
         r["total_batch_kedaluwarsa"] > 0),
        ("Stok kedaluwarsa", r["total_stok_kedaluwarsa"], "unit harus dipisahkan",
         r["total_stok_kedaluwarsa"] > 0),
    ]

    potongan = []

    for label, angka, catatan, peringatan in kartu:
        kelas = "kt-kartu kt-peringatan" if peringatan else "kt-kartu"
        angka_teks = f"{angka:,}".replace(",", ".")

        potongan.append(
            f'<div class="{kelas}">'
            f'<div class="kt-label">{html.escape(label)}</div>'
            f'<div class="kt-angka">{angka_teks}</div>'
            f'<div class="kt-catatan">{html.escape(catatan)}</div>'
            "</div>"
        )

    html_aman('<div class="kt-grid">' + "".join(potongan) + "</div>")


# ---------- Tabel ----------

def lencana(teks, jenis="netral"):
    return Mentah(f'<span class="kt-lencana kt-{jenis}">{html.escape(teks)}</span>')


def _sel(isi):
    return isi if isinstance(isi, Mentah) else html.escape(str(isi))


def tabel_html(kolom, baris, rata_kanan=()):
    kepala = "".join(
        f'<th class="{"kt-kanan" if i in rata_kanan else ""}">{html.escape(k)}</th>'
        for i, k in enumerate(kolom)
    )

    isi = []

    for baris_data in baris:
        sel = "".join(
            f'<td class="{"kt-kanan" if i in rata_kanan else ""}">{_sel(nilai)}</td>'
            for i, nilai in enumerate(baris_data)
        )
        isi.append(f"<tr>{sel}</tr>")

    html_aman(
        '<div class="kt-tabel-bungkus"><table class="kt-tabel">'
        f"<thead><tr>{kepala}</tr></thead><tbody>{''.join(isi)}</tbody>"
        "</table></div>"
    )


def status_batch(batch):
    if batch["jumlah"] <= 0:
        return lencana("Kosong", "netral")

    tanggal = batch.get("kedaluwarsa")

    if not tanggal:
        return lencana("Tanpa tanggal", "netral")

    if sudah_kedaluwarsa(tanggal):
        return lencana("Sudah kedaluwarsa", "bahaya")

    return lencana("Aman", "aman")


def tabel_batch(daftar_batch):
    baris = [
        [nomor, b["id"], b["jumlah"], b.get("kedaluwarsa") or "Tidak ada",
         status_batch(b)]
        for nomor, b in enumerate(daftar_batch, start=1)
    ]

    tabel_html(
        ["No", "Batch", "Stok", "Kedaluwarsa", "Status"],
        baris,
        rata_kanan=(0, 2),
    )


def status_stok(barang):
    if barang["stok"] <= barang["stok_minimum"]:
        return lencana("Stok minimum", "bahaya")

    return lencana("Cukup", "aman")


# ---------- Pemilihan barang (padanan pilih_barang) ----------

def pilih_barang(data, kunci):
    """Cari berdasarkan kode/nama lalu pilih barang. Mengembalikan barang atau None."""
    if not data:
        kosong("Belum ada barang yang terdaftar. Tambahkan barang lebih dulu.")
        return None

    kata_kunci = st.text_input(
        "Cari kode atau nama barang",
        key=f"{kunci}_cari",
        placeholder="Contoh: MKN001 atau indomie (kosongkan untuk semua barang)",
    )

    hasil = filter_barang(data, kata_kunci)

    if not hasil:
        st.warning("Barang tidak ditemukan.")
        return None

    per_kode = {barang["kode"]: barang for barang in hasil}

    kode_terpilih = st.selectbox(
        "Pilih barang",
        options=list(per_kode.keys()),
        format_func=lambda k: (
            f"{k} - {per_kode[k]['nama']} | Stok: {per_kode[k]['stok']}"
        ),
        key=f"{kunci}_pilih",
    )

    return per_kode[kode_terpilih]


def tanggal_ke_teks(tanggal):
    return tanggal.isoformat() if tanggal else None
