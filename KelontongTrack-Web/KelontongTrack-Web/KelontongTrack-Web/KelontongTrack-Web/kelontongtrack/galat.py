"""Jenis galat aplikasi."""


class ValidasiError(ValueError):
    """Input pengguna tidak valid. Pesannya aman ditampilkan langsung ke pengguna."""


class ProdukSudahTerdaftar(ValidasiError):
    """Nama produk sudah ada. Membawa data barang yang sudah terdaftar."""

    def __init__(self, barang):
        super().__init__("Produk sudah terdaftar!")
        self.barang = barang


class PenyimpananError(Exception):
    """Data tidak dapat dibaca atau ditulis ke penyimpanan."""
