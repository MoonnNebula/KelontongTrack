import html

import streamlit as st

from ...laporan import batch_terdekat_kedaluwarsa, hitung_ringkasan, stok_per_kategori
from .. import komponen as k
from ..konteks import muat_semua

PINTASAN = [
    ("tambah-barang", "Tambah barang", ":material/add_box:"),
    ("barang-masuk", "Barang masuk", ":material/move_to_inbox:"),
    ("barang-keluar", "Barang keluar", ":material/outbox:"),
    ("cari-barang", "Cari barang", ":material/search:"),
]


def _kalimat_ringkasan(r):
    bagian = [f"Ada {r['total_barang']} jenis barang dengan total {r['total_stok']} unit di toko."]

    if r["jumlah_stok_rendah"]:
        bagian.append(f"{r['jumlah_stok_rendah']} barang perlu diisi ulang.")

    if r["total_batch_kedaluwarsa"]:
        bagian.append(f"{r['total_batch_kedaluwarsa']} batch sudah kedaluwarsa.")

    if not r["jumlah_stok_rendah"] and not r["total_batch_kedaluwarsa"]:
        bagian.append("Semua stok dalam kondisi baik.")

    return " ".join(bagian)


def _hero(salam, kalimat):
    k.html_aman(
        '<div class="kt-hero">'
        f'<div class="kt-hero-salam">{html.escape(salam)}</div>'
        f'<div class="kt-hero-teks">{html.escape(kalimat)}</div>'
        "</div>"
    )


def _tautan(halaman, label, ikon):
    # 'width' ada di Streamlit versi baru; versi lama tidak mengenalnya.
    # Lebar penuh juga dipaksa lewat CSS, jadi cadangan tanpa opsi tetap rapi.
    for opsi in ({"width": "stretch"}, {}):
        try:
            st.page_link(halaman, label=label, icon=ikon, **opsi)
            return
        except TypeError:
            continue


def _pintasan():
    k.subjudul("Pintasan")
    kolom = st.columns(len(PINTASAN), gap="small")

    for kol, (kunci, label, ikon) in zip(kolom, PINTASAN):
        if kunci in k.HALAMAN:
            with kol:
                _tautan(k.HALAMAN[kunci], label, ikon)


def _panduan_awal():
    k.subjudul("Mulai dari sini")
    langkah = [
        ("1", "Tambah barang", "Daftarkan barang pertama beserta stok awal dan lokasi raknya."),
        ("2", "Catat barang masuk dan keluar", "Setiap perubahan stok tercatat per batch dengan prinsip FEFO."),
        ("3", "Pantau dari dashboard", "Lihat stok menipis, barang kedaluwarsa, dan letaknya di peta rak."),
    ]
    k.html_aman(
        '<div class="kt-langkah">'
        + "".join(
            f'<div class="kt-langkah-item"><div class="kt-nomor">{no}</div>'
            f"<div><b>{html.escape(judul)}</b><br><span>{html.escape(isi)}</span></div></div>"
            for no, judul, isi in langkah
        )
        + "</div>"
    )


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Dashboard", "Ringkasan persediaan toko kelontong Anda.")
    k.tampilkan_pesan()

    if not data:
        _hero(k.salam(), "Selamat datang di KelontongTrack. Belum ada barang, mari mulai dengan menambahkan barang pertama.")
        _pintasan()
        _panduan_awal()
        return

    ringkasan = hitung_ringkasan(data)

    _hero(k.salam(), _kalimat_ringkasan(ringkasan))
    _pintasan()

    k.subjudul("Ringkasan stok")
    k.kartu_ringkasan(ringkasan)

    kiri, kanan = st.columns(2)

    with kiri:
        k.subjudul("Perlu diisi ulang")

        if ringkasan["stok_rendah"]:
            k.tabel_html(
                ["Barang", "Stok", "Minimum"],
                [[b["nama"], b["stok"], b["stok_minimum"]]
                 for b in ringkasan["stok_rendah"][:5]],
                rata_kanan=(1, 2),
            )
        else:
            k.kosong("Semua stok berada di atas batas minimum.")

    with kanan:
        k.subjudul("Segera kedaluwarsa")

        terdekat = batch_terdekat_kedaluwarsa(data, batas=5)

        if terdekat:
            k.tabel_html(
                ["Barang", "Batch", "Stok", "Kedaluwarsa"],
                [[b["nama"], b["id"], b["jumlah"], k.sisa_hari_lencana(b["sisa_hari"])]
                 for b in terdekat],
                rata_kanan=(2,),
            )
        else:
            k.kosong("Belum ada batch bertanggal kedaluwarsa.")

    kiri, kanan = st.columns(2)

    with kiri:
        k.subjudul("Stok per kategori")
        k.bar_kategori(stok_per_kategori(data))

    with kanan:
        k.subjudul("Aktivitas terakhir")

        if riwayat:
            k.tabel_html(
                ["Waktu", "Jenis", "Barang", "Jumlah"],
                [[c["waktu"][5:16], c["jenis"], c["nama"], c["jumlah"]]
                 for c in reversed(riwayat[-5:])],
                rata_kanan=(3,),
            )
        else:
            k.kosong("Belum ada riwayat transaksi.")
