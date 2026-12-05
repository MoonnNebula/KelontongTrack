"""Waktu dalam zona WIB.

Server cloud biasanya memakai UTC, sehingga tanggal 'hari ini' dan cap waktu
riwayat harus dihitung eksplisit dalam WIB agar sesuai dengan toko.
"""

from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo

    WIB = ZoneInfo("Asia/Jakarta")
except Exception:  # tzdata tidak tersedia
    WIB = timezone(timedelta(hours=7))


def sekarang():
    return datetime.now(WIB)


def hari_ini():
    return sekarang().date()


def cap_waktu():
    return sekarang().strftime("%Y-%m-%d %H:%M:%S")


def sudah_kedaluwarsa(tanggal):
    """True jika tanggal (string YYYY-MM-DD) lebih awal dari hari ini."""
    return bool(tanggal) and date.fromisoformat(tanggal) < hari_ini()
