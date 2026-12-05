"""Pengujian logika inti KelontongTrack (tanpa Streamlit).

Jalankan:  python -m unittest discover -s tests -v
"""

import json
import os
import random
import shutil
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kelontongtrack import denah, laporan, pencarian, persediaan  # noqa: E402
from kelontongtrack.galat import (  # noqa: E402
    PenyimpananError,
    ProdukSudahTerdaftar,
    ValidasiError,
)
from kelontongtrack.pengurutan import kelompok_fefo, urutkan_batch_fefo  # noqa: E402
from kelontongtrack.penyimpanan import (  # noqa: E402
    PenyimpananJSON,
    PenyimpananSupabase,
    Repositori,
    buat_repositori,
)
from kelontongtrack.waktu import hari_ini  # noqa: E402

FOLDER_DATA_AWAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtur")


def repo_sementara(awal=None):
    folder = tempfile.mkdtemp()
    return Repositori(PenyimpananJSON(folder), folder_awal=awal), folder


class DasarTes(unittest.TestCase):
    def setUp(self):
        self.repo, self.folder = repo_sementara()
        self.data = self.repo.muat_data()
        self.riwayat = self.repo.muat_riwayat()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def tambah(self, nama="Teh Botol", kategori="1", harga=4000, stok=10,
               lokasi="A1", tanggal="2027-01-01"):
        return persediaan.tambah_barang(
            self.repo, self.data, self.riwayat,
            nama, kategori, harga, stok, lokasi, tanggal,
        )


class TesFEFO(unittest.TestCase):
    def test_insertion_sort_sesuai_aturan(self):
        batch = [
            {"id": "B001", "jumlah": 1, "kedaluwarsa": None},
            {"id": "B002", "jumlah": 1, "kedaluwarsa": "2027-05-01"},
            {"id": "B003", "jumlah": 1, "kedaluwarsa": "2026-01-01"},
            {"id": "B004", "jumlah": 1, "kedaluwarsa": "2027-05-01"},
        ]
        urut = [b["id"] for b in urutkan_batch_fefo(batch)]
        self.assertEqual(urut, ["B003", "B002", "B004", "B001"])

    def test_tidak_mengubah_data_asli(self):
        batch = [
            {"id": "B002", "jumlah": 1, "kedaluwarsa": "2027-01-01"},
            {"id": "B001", "jumlah": 1, "kedaluwarsa": "2026-01-01"},
        ]
        urutkan_batch_fefo(batch)
        self.assertEqual([b["id"] for b in batch], ["B002", "B001"])

    def test_acak_sama_dengan_sorted(self):
        random.seed(1)
        for _ in range(200):
            batch = []
            for i in range(random.randint(0, 12)):
                tgl = random.choice(
                    [None, "2026-03-01", "2026-12-12", "2027-06-15", "2025-01-01"]
                )
                batch.append({"id": f"B{i + 1:03d}", "jumlah": 1, "kedaluwarsa": tgl})
            harapan = sorted(
                batch,
                key=lambda b: (b["kedaluwarsa"] is None,
                               b["kedaluwarsa"] or "9999-12-31", b["id"]),
            )
            self.assertEqual(urutkan_batch_fefo(batch), harapan)

    def test_kelompok_hanya_batch_aktif(self):
        data = [
            {"kode": "X1", "nama": "A", "batch": [
                {"id": "B001", "jumlah": 0, "kedaluwarsa": None}]},
            {"kode": "X2", "nama": "B", "batch": [
                {"id": "B001", "jumlah": 3, "kedaluwarsa": "2027-01-01"},
                {"id": "B002", "jumlah": 2, "kedaluwarsa": "2026-01-01"}]},
        ]
        hasil = kelompok_fefo(data)
        self.assertEqual(len(hasil), 1)
        self.assertEqual([b["id"] for b in hasil[0][1]], ["B002", "B001"])


class TesPencarian(DasarTes):
    def test_linear_search_kode_dan_nama(self):
        self.tambah("Teh Botol Sosro")
        self.tambah("Teh Pucuk", tanggal="2027-02-02")
        self.assertEqual(len(pencarian.cari_barang(self.data, "teh")), 2)
        self.assertEqual(len(pencarian.cari_barang(self.data, "mnu001")), 1)
        self.assertEqual(pencarian.cari_barang(self.data, "tidak ada"), [])

    def test_kata_kunci_kosong(self):
        with self.assertRaisesRegex(ValidasiError, "Kata kunci tidak boleh kosong"):
            pencarian.cari_barang(self.data, "   ")

    def test_filter_barang_kosong_menampilkan_semua(self):
        self.tambah()
        self.assertEqual(len(persediaan.filter_barang(self.data, "")), 1)


class TesTambahBarang(DasarTes):
    def test_berhasil_dan_riwayat(self):
        barang = self.tambah()
        self.assertEqual(barang["kode"], "MNU001")
        self.assertEqual(barang["stok"], 10)
        self.assertEqual(barang["batch"][0]["id"], "B001")
        self.assertEqual(len(self.riwayat), 1)
        self.assertEqual(self.riwayat[0]["jenis"], "Tambah Barang")
        # tersimpan permanen
        self.assertEqual(len(self.repo.muat_data()), 1)
        self.assertEqual(len(self.repo.muat_riwayat()), 1)

    def test_kode_bertambah_per_kategori(self):
        self.tambah("A")
        self.assertEqual(self.tambah("B", tanggal="2027-01-02")["kode"], "MNU002")
        self.assertEqual(self.tambah("C", kategori="2")["kode"], "MKN001")

    def test_duplikat_nama_dinormalisasi(self):
        self.tambah("Teh  Botol")
        with self.assertRaises(ProdukSudahTerdaftar) as c:
            self.tambah("  teh botol ")
        self.assertEqual(c.exception.barang["kode"], "MNU001")

    def test_validasi(self):
        kasus = [
            (dict(nama="  "), "Nama barang tidak boleh kosong"),
            (dict(kategori="9"), "Kategori tidak valid"),
            (dict(harga=-1), "Harga tidak boleh negatif"),
            (dict(stok=-1), "Stok tidak boleh negatif"),
            (dict(harga="abc"), "harus berupa angka"),
            (dict(stok=None), "harus berupa angka"),
            (dict(lokasi=" "), "Lokasi rak tidak boleh kosong"),
            (dict(tanggal="31-12-2026"), "Format tanggal tidak valid"),
        ]
        for argumen, pesan in kasus:
            with self.subTest(pesan=pesan):
                with self.assertRaisesRegex(ValidasiError, pesan):
                    self.tambah(**argumen)
        self.assertEqual(self.data, [])  # tidak ada yang tersimpan

    def test_stok_nol_tanpa_batch_dan_tanggal_diabaikan(self):
        barang = self.tambah(stok=0, tanggal="bukan tanggal")
        self.assertEqual(barang["batch"], [])
        self.assertEqual(self.riwayat, [])


class TesBarangMasuk(DasarTes):
    def setUp(self):
        super().setUp()
        self.barang = self.tambah(stok=10, tanggal="2027-01-01")

    def masuk(self, jumlah, tanggal):
        return persediaan.barang_masuk(
            self.repo, self.data, self.riwayat, self.barang, jumlah, tanggal)

    def test_tanggal_sama_digabung(self):
        id_batch, detail = self.masuk(5, "2027-01-01")
        self.assertEqual(id_batch, "B001")
        self.assertEqual(self.barang["stok"], 15)
        self.assertEqual(len(self.barang["batch"]), 1)
        self.assertIn("digabung", detail)

    def test_tanggal_beda_batch_baru(self):
        id_batch, _ = self.masuk(5, "2026-06-01")
        self.assertEqual(id_batch, "B002")
        self.assertEqual(self.barang["stok"], 15)

    def test_tanpa_tanggal(self):
        self.masuk(2, None)
        id_batch, _ = self.masuk(3, "")
        self.assertEqual(id_batch, "B002")
        self.assertEqual(self.barang["batch"][1]["jumlah"], 5)

    def test_validasi(self):
        for jumlah, pesan in [(0, "lebih dari nol"), (-3, "lebih dari nol"),
                              ("x", "harus berupa angka")]:
            with self.assertRaisesRegex(ValidasiError, pesan):
                self.masuk(jumlah, None)
        with self.assertRaisesRegex(ValidasiError, "Format tanggal"):
            self.masuk(1, "2026/01/01")
        self.assertEqual(self.barang["stok"], 10)

    def test_riwayat_dan_simpan(self):
        self.masuk(5, "2026-06-01")
        r = self.repo.muat_riwayat()[-1]
        self.assertEqual((r["jenis"], r["stok_sebelum"], r["stok_sesudah"]),
                         ("Barang Masuk", 10, 15))
        self.assertEqual(self.repo.muat_data()[0]["stok"], 15)


class TesBarangKeluar(DasarTes):
    def setUp(self):
        super().setUp()
        self.barang = self.tambah(stok=10, tanggal="2027-01-01")
        persediaan.barang_masuk(self.repo, self.data, self.riwayat,
                                self.barang, 4, "2026-06-01")

    def keluar(self, id_batch, jumlah):
        return persediaan.barang_keluar(
            self.repo, self.data, self.riwayat, self.barang, id_batch, jumlah)

    def test_urutan_fefo_batch_awal_adalah_yang_paling_cepat_kedaluwarsa(self):
        urut = persediaan.batch_aktif_fefo(self.barang)
        self.assertEqual([b["id"] for b in urut], ["B002", "B001"])

    def test_kurangi_batch_yang_dipilih(self):
        self.keluar("B002", 3)
        self.assertEqual(self.barang["batch"][1]["jumlah"], 1)
        self.assertEqual(self.barang["batch"][0]["jumlah"], 10)
        self.assertEqual(self.barang["stok"], 11)
        self.assertEqual(self.repo.muat_riwayat()[-1]["jenis"], "Barang Keluar")

    def test_melebihi_stok_batch(self):
        with self.assertRaisesRegex(ValidasiError, "melebihi stok batch"):
            self.keluar("B002", 5)
        self.assertEqual(self.barang["stok"], 14)

    def test_validasi_lain(self):
        with self.assertRaisesRegex(ValidasiError, "lebih dari nol"):
            self.keluar("B001", 0)
        with self.assertRaisesRegex(ValidasiError, "harus berupa angka"):
            self.keluar("B001", "a")
        with self.assertRaisesRegex(ValidasiError, "Nomor batch tidak tersedia"):
            self.keluar("B099", 1)

    def test_batch_habis_tidak_bisa_dipilih_lagi(self):
        self.keluar("B002", 4)
        with self.assertRaisesRegex(ValidasiError, "Nomor batch tidak tersedia"):
            self.keluar("B002", 1)
        self.assertEqual([b["id"] for b in persediaan.batch_aktif_fefo(self.barang)],
                         ["B001"])

    def test_tanpa_stok(self):
        self.keluar("B002", 4)
        self.keluar("B001", 10)
        with self.assertRaisesRegex(ValidasiError, "Tidak ada stok yang tersedia"):
            self.keluar("B001", 1)


class TesStokOpname(DasarTes):
    def setUp(self):
        super().setUp()
        self.barang = self.tambah(stok=10, tanggal="2027-01-01")
        persediaan.barang_masuk(self.repo, self.data, self.riwayat,
                                self.barang, 4, "2026-06-01")
        self.n_riwayat = len(self.riwayat)

    def opname(self, nilai):
        return persediaan.penyesuaian_stok(
            self.repo, self.data, self.riwayat, self.barang, nilai)

    def test_selisih_dicatat_per_batch_dengan_stok_berjalan(self):
        total, stok, perubahan = self.opname({"B001": 7, "B002": 6})
        self.assertEqual((total, stok), (13, 13))
        baru = self.riwayat[self.n_riwayat:]
        self.assertEqual(len(baru), 2)
        self.assertEqual(baru[0]["jenis"], "Penyesuaian Stok - Berkurang")
        self.assertEqual((baru[0]["stok_sebelum"], baru[0]["stok_sesudah"]), (14, 11))
        self.assertEqual(baru[1]["jenis"], "Penyesuaian Stok - Bertambah")
        self.assertEqual((baru[1]["stok_sebelum"], baru[1]["stok_sesudah"]), (11, 13))
        self.assertEqual(len(perubahan), 2)

    def test_tanpa_selisih_tanpa_riwayat(self):
        self.opname({"B001": 10, "B002": 4})
        self.assertEqual(len(self.riwayat), self.n_riwayat)

    def test_input_salah_tidak_mengubah_apa_pun(self):
        with self.assertRaisesRegex(ValidasiError, "tidak boleh negatif"):
            self.opname({"B001": 3, "B002": -1})
        with self.assertRaisesRegex(ValidasiError, "angka yang benar"):
            self.opname({"B001": 3})
        self.assertEqual([b["jumlah"] for b in self.barang["batch"]], [10, 4])
        self.assertEqual(self.barang["stok"], 14)

    def test_barang_tanpa_batch(self):
        kosong = self.tambah("Kosong", stok=0)
        with self.assertRaisesRegex(ValidasiError, "belum memiliki batch"):
            persediaan.penyesuaian_stok(self.repo, self.data, self.riwayat, kosong, {})


class TesLaporan(DasarTes):
    def test_hitungan(self):
        a = self.tambah("A", stok=3, tanggal="2000-01-01")      # kedaluwarsa & stok rendah
        self.tambah("B", stok=50, tanggal="2999-01-01")
        persediaan.barang_masuk(self.repo, self.data, self.riwayat, a, 2, None)
        r = laporan.hitung_ringkasan(self.data)
        self.assertEqual(r["total_barang"], 2)
        self.assertEqual(r["total_stok"], 55)
        self.assertEqual(r["total_batch"], 3)
        self.assertEqual(r["jumlah_stok_rendah"], 1)      # A: 5 <= 5
        self.assertEqual(r["total_batch_kedaluwarsa"], 1)
        self.assertEqual(r["total_stok_kedaluwarsa"], 3)
        self.assertEqual(r["batch_kedaluwarsa"][0]["id"], "B001")

    def test_kedaluwarsa_hari_ini_belum_dianggap_kedaluwarsa(self):
        self.tambah("A", stok=9, tanggal=hari_ini().isoformat())
        self.assertEqual(laporan.hitung_ringkasan(self.data)["total_batch_kedaluwarsa"], 0)


class TesDenah(DasarTes):
    def test_normalisasi_lokasi(self):
        for teks in ["A1", "a1", " Rak A1 ", "rak-a1", "RAK  a01", "RakA1", "Rack A1", "A 1"]:
            with self.subTest(teks=teks):
                self.assertEqual(denah.normalisasi_lokasi(teks), ("A", 1))
        self.assertEqual(denah.normalisasi_lokasi("Rak B12"), ("B", 12))
        for teks in ["Gudang belakang", "", None, "Rak", "12"]:
            with self.subTest(teks=teks):
                self.assertIsNone(denah.normalisasi_lokasi(teks))

    def test_susun_denah_menggabungkan_penulisan_lokasi(self):
        self.tambah("Susu A", lokasi="B2", tanggal="2027-01-01")
        self.tambah("Susu B", lokasi="Rak B2", tanggal="2027-01-01")
        self.tambah("Mie", kategori="2", lokasi="A3", tanggal="2027-01-01")
        self.tambah("Barang gudang", kategori="5", lokasi="Gudang belakang",
                    tanggal="2027-01-01")
        d = denah.susun_denah(self.data)
        self.assertEqual(d["baris"], ["A", "B"])
        self.assertEqual(d["jumlah_kolom"], 3)
        self.assertEqual(len(d["petak"][("B", 2)]), 2)
        self.assertEqual(list(d["lainnya"]), ["Gudang belakang"])

    def test_denah_data_pengguna(self):
        repo, folder = repo_sementara(awal=FOLDER_DATA_AWAL)
        try:
            d = denah.susun_denah(repo.muat_data())
            self.assertEqual(d["baris"], ["A", "B", "C"])  # fixtur: A1, Rak A1, Rak B2, C1
            self.assertEqual(d["lainnya"], {})
            self.assertEqual(len(d["petak"][("A", 1)]), 2)  # "A1" dan "Rak A1"
        finally:
            shutil.rmtree(folder, ignore_errors=True)


class TesPenyimpanan(unittest.TestCase):
    def test_seed_dari_data_awal_dan_migrasi(self):
        repo, folder = repo_sementara(awal=FOLDER_DATA_AWAL)
        try:
            data = repo.muat_data()
            self.assertGreater(len(data), 0)
            for b in data:
                self.assertEqual(b["stok"], sum(x["jumlah"] for x in b["batch"]))
            self.assertGreater(len(repo.muat_riwayat()), 0)
            self.assertTrue(os.path.exists(os.path.join(folder, "barang.json")))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_migrasi_format_lama(self):
        repo, folder = repo_sementara()
        try:
            repo.backend.tulis("barang", [
                {"kode": "MNU001", "nama": "Lama", "kategori": "Minuman", "harga": 1,
                 "stok": 7, "lokasi": "A1", "kedaluwarsa": "2027-01-01"}])
            b = repo.muat_data()[0]
            self.assertEqual(b["batch"], [{"id": "B001", "jumlah": 7,
                                           "kedaluwarsa": "2027-01-01"}])
            self.assertEqual(b["stok_minimum"], 5)
            self.assertEqual(repo.backend.baca("barang")[0]["batch"][0]["id"], "B001")
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_file_rusak_tidak_ditimpa(self):
        repo, folder = repo_sementara()
        try:
            with open(os.path.join(folder, "barang.json"), "w") as f:
                f.write("{rusak")
            with self.assertRaises(PenyimpananError):
                repo.muat_data()
            with open(os.path.join(folder, "barang.json")) as f:
                self.assertEqual(f.read(), "{rusak")
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    def test_buat_repositori_memilih_backend(self):
        self.assertIsInstance(buat_repositori("x").backend, PenyimpananJSON)
        self.assertIsInstance(
            buat_repositori("x", supabase_url="http://h", supabase_kunci="k").backend,
            PenyimpananSupabase)


class ServerSupabasePalsu(BaseHTTPRequestHandler):
    """Meniru perilaku PostgREST untuk tabel kv_store."""
    tabel = {}
    log = []

    def log_message(self, *a):
        pass

    def _kirim(self, kode, isi=None):
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if isi is not None:
            self.wfile.write(json.dumps(isi).encode())

    def _sah(self):
        return (self.headers.get("apikey") == "KUNCI-RAHASIA"
                and self.headers.get("Authorization") == "Bearer KUNCI-RAHASIA")

    def do_GET(self):
        if not self._sah():
            return self._kirim(401, {"message": "unauthorized"})
        u = urlparse(self.path)
        kunci = parse_qs(u.query)["kunci"][0].removeprefix("eq.")
        self.log.append(("GET", kunci))
        self._kirim(200, [{"nilai": self.tabel[kunci]}] if kunci in self.tabel else [])

    def do_POST(self):
        if not self._sah():
            return self._kirim(401, {"message": "unauthorized"})
        isi = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert "merge-duplicates" in self.headers["Prefer"]
        assert "on_conflict=kunci" in self.path
        self.tabel[isi["kunci"]] = isi["nilai"]
        self.log.append(("POST", isi["kunci"]))
        self._kirim(201)


class TesSupabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ServerSupabasePalsu.tabel = {}
        cls.server = HTTPServer(("127.0.0.1", 0), ServerSupabasePalsu)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_alur_lengkap_dengan_seed_dan_persisten(self):
        ServerSupabasePalsu.tabel.clear()
        repo = buat_repositori("x", FOLDER_DATA_AWAL, self.url, "KUNCI-RAHASIA")
        data = repo.muat_data()
        riwayat = repo.muat_riwayat()
        jumlah_awal = len(data)
        self.assertGreater(jumlah_awal, 0)               # terisi dari data awal pengguna

        persediaan.tambah_barang(repo, data, riwayat, "Produk Cloud", "3",
                                 2500, 12, "C3", "2027-09-09")

        # "restart aplikasi": repositori baru membaca dari database
        repo2 = buat_repositori("x", FOLDER_DATA_AWAL, self.url, "KUNCI-RAHASIA")
        data2 = repo2.muat_data()
        self.assertEqual(len(data2), jumlah_awal + 1)
        self.assertEqual(data2[-1]["nama"], "Produk Cloud")
        self.assertEqual(repo2.muat_riwayat()[-1]["jenis"], "Tambah Barang")

    def test_kunci_salah(self):
        repo = buat_repositori("x", None, self.url, "SALAH")
        with self.assertRaisesRegex(PenyimpananError, "401"):
            repo.muat_data()

    def test_server_tidak_ada(self):
        repo = buat_repositori("x", None, "http://127.0.0.1:9", "k")
        with self.assertRaisesRegex(PenyimpananError, "Tidak dapat terhubung"):
            repo.muat_data()


if __name__ == "__main__":
    unittest.main(verbosity=2)
