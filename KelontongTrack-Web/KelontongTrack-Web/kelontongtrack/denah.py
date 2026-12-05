"""Denah rak: mengelompokkan barang berdasarkan kode lokasi (mis. A1, B2).

Lokasi di data berupa teks bebas, jadi penulisan seperti "A1", "a1", "Rak A1",
dan "rak-a1" disamakan menjadi "A1". Huruf menunjukkan baris rak dan angka
menunjukkan petak di rak tersebut. Lokasi yang tidak berpola huruf+angka
(mis. "Gudang belakang") dikelompokkan sebagai lokasi lain.
"""

import re

POLA_LOKASI = re.compile(r"^([a-z]+)[\s\-_.]*(\d+)$")
AWALAN_RAK = re.compile(r"^(?:rak|rack)[\s\-_.:]*")


def normalisasi_lokasi(lokasi):
    """Kembalikan (huruf, nomor) atau None jika lokasi tidak berpola."""
    teks = " ".join(str(lokasi or "").casefold().split())

    for kandidat in (AWALAN_RAK.sub("", teks), teks):
        cocok = POLA_LOKASI.match(kandidat)

        if cocok:
            return cocok.group(1).upper(), int(cocok.group(2))

    return None


def kode_petak(huruf, nomor):
    return f"{huruf}{nomor}"


def susun_denah(data):
    """Susun denah dari data barang.

    Mengembalikan dict:
      baris   : daftar huruf baris, terurut
      jumlah_kolom : nomor petak terbesar (semua baris disejajarkan)
      petak   : {(huruf, nomor): [barang, ...]}
      lainnya : {teks_lokasi: [barang, ...]}
    """
    petak = {}
    lainnya = {}

    for barang in data:
        posisi = normalisasi_lokasi(barang["lokasi"])

        if posisi is None:
            teks = (barang["lokasi"] or "").strip() or "Tanpa lokasi"
            lainnya.setdefault(teks, []).append(barang)
        else:
            petak.setdefault(posisi, []).append(barang)

    baris = sorted({huruf for huruf, _ in petak}, key=lambda h: (len(h), h))
    jumlah_kolom = max((nomor for _, nomor in petak), default=0)

    return {
        "baris": baris,
        "jumlah_kolom": jumlah_kolom,
        "petak": petak,
        "lainnya": lainnya,
    }
