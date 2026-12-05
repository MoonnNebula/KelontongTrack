import html

import streamlit as st

from ...denah import kode_petak, normalisasi_lokasi, susun_denah
from ...galat import ValidasiError
from ...pencarian import cari_barang
from ...persediaan import batch_aktif_fefo
from ...waktu import sudah_kedaluwarsa
from .. import komponen as k
from ..konteks import muat_semua

LEBAR_PETAK = 140  # px, lebar minimum satu petak


def _perlu_perhatian(daftar_barang):
    for barang in daftar_barang:
        if barang["stok"] <= barang["stok_minimum"]:
            return True

        if any(
            b["jumlah"] > 0 and sudah_kedaluwarsa(b.get("kedaluwarsa"))
            for b in barang["batch"]
        ):
            return True

    return False


def _isi_petak(daftar_barang, maks=3):
    baris = [
        f"<div>{html.escape(b['nama'])} ({b['stok']})</div>"
        for b in daftar_barang[:maks]
    ]

    if len(daftar_barang) > maks:
        baris.append(f'<div class="kt-sisa">+{len(daftar_barang) - maks} barang lagi</div>')

    return "".join(baris)


def _petak_html(label, daftar_barang, cocok):
    if not daftar_barang:
        return (
            '<div class="kt-petak kt-petak-kosong">'
            f'<div class="kt-kode">{html.escape(label)}</div>'
            '<div class="kt-isi kt-sisa">Kosong</div></div>'
        )

    kelas = "kt-petak"

    if cocok:
        kelas += " kt-petak-cocok"
    elif _perlu_perhatian(daftar_barang):
        kelas += " kt-petak-perhatian"

    return (
        f'<div class="{kelas}">'
        f'<div class="kt-kode">{html.escape(label)}</div>'
        f'<div class="kt-isi">{_isi_petak(daftar_barang)}</div></div>'
    )


def _gambar_denah(denah, petak_cocok, lokasi_lain_cocok):
    if not denah["baris"]:
        return

    n = denah["jumlah_kolom"]
    baris_html = []

    for huruf in denah["baris"]:
        petak = []

        for nomor in range(1, n + 1):
            isi = denah["petak"].get((huruf, nomor), [])
            petak.append(
                _petak_html(kode_petak(huruf, nomor), isi, (huruf, nomor) in petak_cocok)
            )

        baris_html.append(
            '<div class="kt-rak">'
            f'<div class="kt-rak-nama">Rak {html.escape(huruf)}</div>'
            f'<div class="kt-petak-baris" style="grid-template-columns:'
            f'repeat({n},minmax({LEBAR_PETAK}px,1fr));min-width:{n * (LEBAR_PETAK + 8)}px">'
            f'{"".join(petak)}</div></div>'
        )

    k.html_aman('<div class="kt-denah">' + "".join(baris_html) + "</div>")


def _legenda():
    k.html_aman(
        '<div class="kt-legenda">'
        '<span class="kt-l-cocok">Hasil pencarian</span>'
        '<span class="kt-l-perhatian">Ada stok minimum atau kedaluwarsa</span>'
        '<span class="kt-l-kosong">Petak kosong</span>'
        "</div>"
    )


def _teks_batch(barang):
    aktif = batch_aktif_fefo(barang)

    if not aktif:
        return "Belum ada stok"

    return "; ".join(
        f"{b['id']} ({b['jumlah']}, exp {b.get('kedaluwarsa') or 'tanpa tanggal'})"
        for b in aktif
    )


def _tabel_isi(daftar_barang):
    k.tabel_html(
        ["Kode", "Barang", "Stok", "Batch (urutan FEFO)", "Status"],
        [[b["kode"], b["nama"], b["stok"], _teks_batch(b), k.status_stok(b)]
         for b in daftar_barang],
        rata_kanan=(2,),
    )


def tampilkan():
    repo, data, riwayat = muat_semua()

    k.judul_halaman("Peta rak", "Lihat letak barang di rak beserta batch yang tersimpan.")
    k.tampilkan_pesan()

    if not data:
        k.kosong("Belum ada barang. Mulai dari menu Tambah barang.")
        return

    denah = susun_denah(data)

    kata_kunci = st.text_input(
        "Cari barang di rak",
        key="peta_cari",
        placeholder="Contoh: susu, indomie, atau MKN001",
    )

    petak_cocok = set()
    lokasi_lain_cocok = set()

    if kata_kunci.strip():
        try:
            hasil = cari_barang(data, kata_kunci)  # Linear Search
        except ValidasiError as galat:
            st.error(str(galat))
            hasil = []

        if not hasil:
            st.warning("Barang tidak ditemukan.")

        for barang in hasil:
            posisi = normalisasi_lokasi(barang["lokasi"])

            if posisi:
                petak_cocok.add(posisi)
            else:
                lokasi_lain_cocok.add(barang["lokasi"])

            k.subjudul(f"{barang['nama']} ({barang['kode']})")
            k.keterangan(f"Lokasi: {barang['lokasi']}  |  Stok total: {barang['stok']}")

            aktif = batch_aktif_fefo(barang)

            if aktif:
                k.tabel_batch(aktif)
                k.keterangan(f"Ambil lebih dulu batch {aktif[0]['id']} (paling cepat kedaluwarsa).")
            else:
                k.kosong("Belum ada stok pada batch mana pun.")

    k.subjudul("Denah rak")
    _gambar_denah(denah, petak_cocok, lokasi_lain_cocok)

    if denah["baris"]:
        _legenda()

    if denah["lainnya"]:
        k.subjudul("Lokasi lain")
        k.keterangan("Lokasi yang tidak berformat huruf dan angka (mis. A1) tidak bisa digambar di denah.")

        for teks, daftar in denah["lainnya"].items():
            tanda = "  (hasil pencarian)" if teks in lokasi_lain_cocok else ""
            st.markdown(f"**{teks}**{tanda}")
            _tabel_isi(daftar)

    k.subjudul("Isi rak")

    opsi = {
        kode_petak(h, n): daftar
        for (h, n), daftar in sorted(denah["petak"].items(), key=lambda x: (len(x[0][0]), x[0]))
    }

    if not opsi:
        return

    pilihan_awal = 0

    if petak_cocok:
        pertama = sorted(petak_cocok, key=lambda x: (len(x[0]), x))[0]
        pilihan_awal = list(opsi).index(kode_petak(*pertama))

    pilih = st.selectbox("Pilih petak rak", list(opsi.keys()), index=pilihan_awal,
                         key=f"peta_pilih_{pilihan_awal}")
    _tabel_isi(opsi[pilih])
