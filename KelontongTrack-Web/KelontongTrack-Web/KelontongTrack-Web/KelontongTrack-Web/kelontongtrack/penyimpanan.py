"""Penyimpanan data.

Dua backend dengan antarmuka yang sama:
  * PenyimpananJSON     - file JSON lokal (sama seperti program CLI asli).
  * PenyimpananSupabase - database Postgres di cloud (Supabase) lewat REST API,
                          agar data tidak hilang saat aplikasi di-deploy.

Bentuk datanya identik dengan barang.json dan riwayat.json milik program asli;
database hanya menyimpan keduanya sebagai dokumen JSON (tabel kv_store).
"""

import json
import os
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from .galat import PenyimpananError
from .konstanta import (
    FILE_DATA,
    FILE_RIWAYAT,
    KUNCI_DATA,
    KUNCI_RIWAYAT,
    STOK_MINIMUM_DEFAULT,
)


# ==========================================
# BACKEND
# ==========================================

class PenyimpananJSON:
    nama = "File lokal (JSON)"
    permanen = False  # tidak aman untuk hosting cloud (disk bersifat sementara)

    def __init__(self, folder):
        self.folder = folder

    def _jalur(self, kunci):
        return os.path.join(self.folder, f"{kunci}.json")

    def baca(self, kunci):
        jalur = self._jalur(kunci)

        if not os.path.exists(jalur):
            return None

        try:
            with open(jalur, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError) as galat:
            raise PenyimpananError(
                f"File {kunci}.json tidak dapat dibaca: {galat}"
            ) from galat

    def tulis(self, kunci, nilai):
        os.makedirs(self.folder, exist_ok=True)
        jalur = self._jalur(kunci)

        # Tulis ke file sementara lalu ganti, agar file tidak rusak
        # jika proses terhenti di tengah penulisan.
        fd, sementara = tempfile.mkstemp(dir=self.folder, suffix=".tmp")

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(nilai, file, indent=4, ensure_ascii=False)

            os.replace(sementara, jalur)
        except OSError as galat:
            if os.path.exists(sementara):
                os.remove(sementara)
            raise PenyimpananError(
                f"Gagal menyimpan {kunci}.json: {galat}"
            ) from galat


class PenyimpananSupabase:
    nama = "Database cloud (Supabase)"
    permanen = True

    TABEL = "kv_store"

    def __init__(self, url, kunci_api, batas_waktu=15):
        self.url = url.rstrip("/")
        self.kunci_api = kunci_api
        self.batas_waktu = batas_waktu

    def _minta(self, metode, jalur, isi=None, header=None):
        headers = {
            "apikey": self.kunci_api,
            "Authorization": f"Bearer {self.kunci_api}",
            "Content-Type": "application/json",
        }
        headers.update(header or {})

        data = None if isi is None else json.dumps(isi).encode("utf-8")
        permintaan = urllib.request.Request(
            f"{self.url}/rest/v1/{jalur}",
            data=data,
            method=metode,
            headers=headers,
        )

        try:
            with urllib.request.urlopen(
                permintaan, timeout=self.batas_waktu
            ) as respons:
                badan = respons.read()
        except urllib.error.HTTPError as galat:
            rincian = galat.read().decode("utf-8", "replace")[:300]
            raise PenyimpananError(
                f"Database menolak permintaan (HTTP {galat.code}): {rincian}"
            ) from galat
        except (urllib.error.URLError, TimeoutError, OSError) as galat:
            raise PenyimpananError(
                f"Tidak dapat terhubung ke database: {galat}"
            ) from galat

        return json.loads(badan) if badan else None

    def baca(self, kunci):
        kunci_url = urllib.parse.quote(kunci, safe="")
        baris = self._minta(
            "GET",
            f"{self.TABEL}?kunci=eq.{kunci_url}&select=nilai",
        )

        if not baris:
            return None

        return baris[0]["nilai"]

    def tulis(self, kunci, nilai):
        self._minta(
            "POST",
            f"{self.TABEL}?on_conflict=kunci",
            isi={
                "kunci": kunci,
                "nilai": nilai,
                "diperbarui": datetime.now(timezone.utc).isoformat(),
            },
            header={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )


# ==========================================
# REPOSITORI (padanan muat_data, simpan_data, muat_riwayat, simpan_riwayat)
# ==========================================

def migrasi_data(data):
    """Migrasi data lama ke sistem batch (logika sama dengan muat_data asli)."""
    for barang in data:
        if "batch" not in barang:
            stok_lama = barang.get("stok", 0)

            batch_lama = []

            if stok_lama > 0:
                batch_lama.append({
                    "id": "B001",
                    "jumlah": stok_lama,
                    "kedaluwarsa": barang.get("kedaluwarsa")
                })

            barang["batch"] = batch_lama

        barang.setdefault("stok_minimum", STOK_MINIMUM_DEFAULT)

        for nomor, batch in enumerate(barang["batch"], start=1):
            batch.setdefault("id", f"B{nomor:03d}")
            batch.setdefault("jumlah", 0)
            batch.setdefault("kedaluwarsa", None)

        barang["stok"] = sum(
            batch["jumlah"] for batch in barang["batch"]
        )

    return data


class Repositori:
    def __init__(self, backend, folder_awal=None):
        """folder_awal: folder berisi barang.json/riwayat.json untuk mengisi
        penyimpanan yang masih kosong (data awal)."""
        self.backend = backend
        self.folder_awal = folder_awal

    @property
    def nama_penyimpanan(self):
        return self.backend.nama

    @property
    def permanen(self):
        return self.backend.permanen

    def _data_awal(self, nama_file):
        if self.folder_awal:
            jalur = os.path.join(self.folder_awal, nama_file)

            if os.path.exists(jalur):
                try:
                    with open(jalur, "r", encoding="utf-8") as file:
                        isi = json.load(file)

                    if isinstance(isi, list):
                        return isi
                except (json.JSONDecodeError, OSError):
                    pass

        return []

    def _baca_atau_buat(self, kunci, nama_file):
        nilai = self.backend.baca(kunci)

        if nilai is None:
            nilai = self._data_awal(nama_file)
            self.backend.tulis(kunci, nilai)

        if not isinstance(nilai, list):
            raise PenyimpananError(f"Format {nama_file} tidak sesuai.")

        return nilai

    def muat_data(self):
        data = self._baca_atau_buat(KUNCI_DATA, FILE_DATA)

        sebelum = json.dumps(data, sort_keys=True)
        data = migrasi_data(data)

        # Simpan hanya jika migrasi mengubah sesuatu.
        if json.dumps(data, sort_keys=True) != sebelum:
            self.simpan_data(data)

        return data

    def simpan_data(self, data):
        self.backend.tulis(KUNCI_DATA, data)

    def muat_riwayat(self):
        return self._baca_atau_buat(KUNCI_RIWAYAT, FILE_RIWAYAT)

    def simpan_riwayat(self, riwayat):
        self.backend.tulis(KUNCI_RIWAYAT, riwayat)


def buat_repositori(folder_data, folder_awal=None, supabase_url=None, supabase_kunci=None):
    """Pakai Supabase jika URL dan kunci tersedia, jika tidak pakai file JSON."""
    if supabase_url and supabase_kunci:
        backend = PenyimpananSupabase(supabase_url, supabase_kunci)
    else:
        backend = PenyimpananJSON(folder_data)

    return Repositori(backend, folder_awal=folder_awal)
