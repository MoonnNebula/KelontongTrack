"""Komponen tampilan yang dipakai ulang oleh semua halaman."""

import html

import streamlit as st

from ..persediaan import filter_barang
from ..waktu import sekarang, sudah_kedaluwarsa, tanggal_indonesia


# Diisi oleh app.py agar halaman mana pun bisa membuat pintasan ke halaman lain.
HALAMAN = {}


def salam():
    jam = sekarang().hour

    if jam < 11:
        return "Selamat pagi"
    if jam < 15:
        return "Selamat siang"
    if jam < 18:
        return "Selamat sore"

    return "Selamat malam"


class Mentah(str):
    """Penanda HTML yang sudah aman (tidak di-escape lagi)."""


def html_aman(isi):
    st.markdown(isi, unsafe_allow_html=True)


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


# ---------- Teks dan pesan ----------

def judul_halaman(judul, keterangan=""):
    sub = f"<p>{html.escape(keterangan)}</p>" if keterangan else ""
    html_aman(
        '<div class="kt-judul">'
        f"<div><h1>{html.escape(judul)}</h1>{sub}</div>"
        f'<div class="kt-tanggal">{html.escape(tanggal_indonesia())}</div>'
        "</div>"
    )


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

IKON = {
    "paket": (
        '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73'
        'l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/>'
        '<line x1="12" y1="22.08" x2="12" y2="12"/>'
    ),
    "lapisan": (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/>'
        '<polyline points="2 12 12 17 22 12"/>'
    ),
    "kisi": (
        '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>'
    ),
    "peringatan": (
        '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
    "jam": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "batal": (
        '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/>'
        '<line x1="9" y1="9" x2="15" y2="15"/>'
    ),
}


def _ikon(nama):
    return (
        '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{IKON[nama]}</svg>"
    )


def kartu_ringkasan(ringkasan):
    r = ringkasan
    # (label, angka, catatan, ikon, nada saat angka > 0)
    kartu = [
        ("Jenis barang", r["total_barang"], "terdaftar", "paket", None),
        ("Total seluruh stok", r["total_stok"], "unit di semua batch", "lapisan", None),
        ("Batch aktif", r["total_batch"], "batch dengan stok", "kisi", None),
        ("Stok minimum", r["jumlah_stok_rendah"], "barang perlu diisi ulang",
         "peringatan", "waspada"),
        ("Batch kedaluwarsa", r["total_batch_kedaluwarsa"], "masih ada stok",
         "jam", "bahaya"),
        ("Stok kedaluwarsa", r["total_stok_kedaluwarsa"], "unit harus dipisahkan",
         "batal", "bahaya"),
    ]

    potongan = []

    for label, angka, catatan, ikon, nada in kartu:
        kelas = "kt-kartu"

        if nada and angka > 0:
            kelas += f" kt-nada-{nada}"

        angka_teks = f"{angka:,}".replace(",", ".")

        potongan.append(
            f'<div class="{kelas}">'
            f'<div class="kt-ikon">{_ikon(ikon)}</div>'
            "<div>"
            f'<div class="kt-label">{html.escape(label)}</div>'
            f'<div class="kt-angka">{angka_teks}</div>'
            f'<div class="kt-catatan">{html.escape(catatan)}</div>'
            "</div></div>"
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


def bar_kategori(daftar):
    """daftar: [(kategori, total_stok, jumlah_jenis)] -> grafik batang horizontal."""
    if not daftar:
        return

    maks = max(total for _, total, _ in daftar) or 1
    baris = []

    for nama, total, jenis in daftar:
        lebar = round(total / maks * 100)
        baris.append(
            '<div class="kt-bar-baris">'
            f'<div class="kt-bar-label"><span>{html.escape(nama)}</span>'
            f'<span>{total} unit &middot; {jenis} jenis</span></div>'
            f'<div class="kt-bar"><div class="kt-bar-isi" style="width:{lebar}%"></div></div>'
            "</div>"
        )

    html_aman('<div class="kt-panel">' + "".join(baris) + "</div>")


def sisa_hari_lencana(sisa):
    if sisa < 0:
        return lencana(f"Lewat {-sisa} hari", "bahaya")
    if sisa == 0:
        return lencana("Hari ini", "bahaya")
    if sisa <= 30:
        return lencana(f"{sisa} hari lagi", "waspada")

    return lencana(f"{sisa} hari lagi", "aman")
