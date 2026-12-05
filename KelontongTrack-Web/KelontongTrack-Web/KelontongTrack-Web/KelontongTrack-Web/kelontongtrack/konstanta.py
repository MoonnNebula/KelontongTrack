"""Konstanta yang sama dengan program CLI asli."""

FILE_DATA = "barang.json"
FILE_RIWAYAT = "riwayat.json"

# Kunci penyimpanan (nama file tanpa ekstensi dipakai juga sebagai kunci di database)
KUNCI_DATA = "barang"
KUNCI_RIWAYAT = "riwayat"

KATEGORI = {
    "1": ("Minuman", "MNU"),
    "2": ("Makanan", "MKN"),
    "3": ("Snack", "SNK"),
    "4": ("Kebutuhan Rumah Tangga", "RMT"),
    "5": ("Lainnya", "LNN"),
}

STOK_MINIMUM_DEFAULT = 5
