# KelontongTrack (versi web)

Sistem pengelolaan persediaan dan penataan lokasi barang untuk toko kelontong,
dikembangkan dari program CLI menjadi aplikasi web dengan **Python + Streamlit**.

Fitur: Dashboard, Tambah Barang, Daftar Barang, Barang Masuk, Barang Keluar,
Cari Barang (**Linear Search**), Peta Rak (denah visual lokasi barang), Urutkan Batch (**Insertion Sort**, prinsip **FEFO**),
Laporan Persediaan, Riwayat Stok, dan Stok Opname.

## Struktur folder

```
KelontongTrack-Web/
├── app.py                      # titik masuk: navigasi sidebar + tema
├── requirements.txt
├── .streamlit/
│   ├── config.toml             # tema hijau-krem-emas
│   └── secrets.toml.example    # contoh konfigurasi rahasia (Supabase, kata sandi)
├── assets/                     # logo keranjang (logo.svg, logo.png)
├── data/
│   ├── barang.json             # data dasar (kosong); aplikasi mulai dari nol
│   └── riwayat.json
├── sql/skema_supabase.sql      # tabel untuk database cloud
├── kelontongtrack/
│   ├── konstanta.py            # KATEGORI, stok minimum
│   ├── galat.py                # jenis error
│   ├── waktu.py                # tanggal/waktu WIB, cek kedaluwarsa
│   ├── pengurutan.py           # Insertion Sort + FEFO     (dari pengurutan.py asli)
│   ├── pencarian.py            # Linear Search             (dari pencarian.py asli)
│   ├── persediaan.py           # tambah, masuk, keluar, opname (dari data_barang.py asli)
│   ├── laporan.py              # perhitungan laporan       (dari laporan.py asli)
│   ├── denah.py                # pengelompokan barang per petak rak (fitur Peta rak)
│   ├── penyimpanan.py          # JSON lokal / Supabase
│   └── ui/                     # tampilan Streamlit (tema, komponen, halaman/)
└── tests/test_logika.py        # pengujian logika inti
```

Logika inti (`pengurutan`, `pencarian`, `persediaan`, `laporan`) tidak memakai Streamlit,
sehingga mudah diuji dan dikembangkan. Folder `ui/` hanya menampilkan dan memanggil logika tersebut.

## Peta rak

Menu **Peta rak** menggambar denah dari kolom lokasi barang. Huruf menunjukkan baris rak
dan angka menunjukkan petak (contoh: `B2` = Rak B, petak 2). Penulisan `B2`, `b2`, dan
`Rak B2` dianggap sama. Ketik nama barang (mis. "susu") untuk melihat batch-nya dan
petak rak yang menyala. Lokasi yang tidak berformat huruf+angka ditampilkan terpisah
di bagian "Lokasi lain".

## Menjalankan di komputer sendiri

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Browser akan terbuka di http://localhost:8501. Tanpa konfigurasi tambahan, data
disimpan di folder `data/` (mode lokal, sama seperti program CLI). Aplikasi dimulai
dengan data kosong, jadi isi barang pertama lewat menu Tambah barang.

Menjalankan pengujian:

```bash
python -m unittest discover -s tests -v
```

## Penyimpanan data di cloud (Supabase)

Disk di hosting cloud bersifat sementara: file JSON akan kembali ke isi awal saat
aplikasi restart atau di-deploy ulang. Karena itu aplikasi mendukung database
Supabase (Postgres gratis). Data tetap disimpan dalam bentuk yang sama dengan
`barang.json` dan `riwayat.json`.

1. Buat akun dan proyek baru di https://supabase.com.
2. Buka **SQL Editor > New query**, tempel isi `sql/skema_supabase.sql`, lalu **Run**.
3. Buka **Project Settings > API**. Catat **Project URL** dan kunci
   **service_role** (atau *secret key*). Kunci ini rahasia: jangan dimasukkan ke GitHub.
4. Isi konfigurasi:
   - Lokal: salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`.
   - Cloud: tempel isinya di Streamlit Cloud pada **App settings > Secrets**.

   ```toml
   [supabase]
   url = "https://xxxxxxxxxxxx.supabase.co"
   key = "kunci-service-role-anda"
   ```
5. Jalankan ulang aplikasi. Pada pemakaian pertama, database dibuat kosong (mengikuti
   `data/barang.json` dan `data/riwayat.json` yang berisi daftar kosong), lalu Anda
   mengisi data lewat menu Tambah barang. Sidebar akan menampilkan
   "Database cloud (Supabase)".

Jika suatu saat ingin memuat data awal (mis. dari program CLI lama), isi kedua file di
folder `data/` dengan format JSON yang sama sebelum aplikasi pertama kali dijalankan
pada database yang masih kosong.

Catatan: proyek Supabase gratis dijeda otomatis jika tidak dipakai sekitar 7 hari;
aktifkan kembali dari dashboard Supabase.

### Kata sandi aplikasi (opsional)

Tautan aplikasi bersifat publik. Agar tidak sembarang orang bisa mengubah stok,
tambahkan di Secrets:

```toml
[auth]
password = "kata-sandi-anda"
```

## Mengunggah ke GitHub

1. Buat akun di https://github.com, lalu **New repository**. Beri nama
   `kelontongtrack`. Disarankan pilih **Private** karena `data/` berisi data toko.
2. Di folder proyek, jalankan:

   ```bash
   git init
   git add .
   git commit -m "KelontongTrack versi web"
   git branch -M main
   git remote add origin https://github.com/USERNAME/kelontongtrack.git
   git push -u origin main
   ```

   Pastikan `.streamlit/secrets.toml` tidak ikut terunggah (sudah ada di `.gitignore`).

## Deploy ke Streamlit Community Cloud

1. Buka https://share.streamlit.io dan masuk dengan akun GitHub.
2. Klik **Create app**, pilih repository `kelontongtrack`, branch `main`, dan
   file utama `app.py`.
3. Buka **Advanced settings > Secrets**, tempel isi konfigurasi Supabase (dan kata sandi).
4. Klik **Deploy**. Setelah beberapa menit, aplikasi bisa dibuka lewat tautan
   `https://nama-aplikasi.streamlit.app` dari laptop maupun HP.

Setiap `git push` ke branch `main` akan memperbarui aplikasi secara otomatis.

## Perbedaan dengan program CLI

- Input `input()` diganti form, pilihan, dan tombol; pesan `print()` menjadi notifikasi.
  Teks pesan validasi tetap sama.
- Tanggal dan cap waktu memakai WIB (server cloud memakai UTC).
- Stok opname memeriksa semua isian lebih dulu, baru menyimpan, sehingga isian yang
  salah tidak menyisakan perubahan setengah jadi.
- Jika data tidak dapat dibaca, aplikasi berhenti dengan pesan error dan tidak
  menimpa data dengan daftar kosong.
- Riwayat ditampilkan dari yang terbaru, dengan nomor urut pencatatan asli.
