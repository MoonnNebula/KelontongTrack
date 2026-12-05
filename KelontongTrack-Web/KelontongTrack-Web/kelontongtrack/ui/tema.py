"""Tema visual: hijau daun, krem, dan emas (warna warung/kelontong).

Hijau = sembako dan hasil bumi, putih kehijauan = latar bersih, emas = label harga.
"""

import streamlit as st

LOGO_URI = "data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%2040%2040%22%20width=%2240%22%20height=%2240%22%3E%20%3Crect%20width=%2240%22%20height=%2240%22%20rx=%2210%22%20fill=%22%23E0A526%22/%3E%20%3Cpath%20d=%22M14%2015%20L17.6%208.8%20M26%2015%20L22.4%208.8%22%20stroke=%22%23153F2C%22%20stroke-width=%222.4%22%20stroke-linecap=%22round%22%20fill=%22none%22/%3E%20%3Crect%20x=%227%22%20y=%2214.4%22%20width=%2226%22%20height=%223.4%22%20rx=%221.7%22%20fill=%22%23153F2C%22/%3E%20%3Cpath%20d=%22M9.4%2018.6h21.2l-2.5%2011.6a2%202%200%200%201-2%201.6H13.9a2%202%200%200%201-2-1.6z%22%20fill=%22%23153F2C%22/%3E%20%3Cpath%20d=%22M16%2021.6v6.2M20%2021.6v6.2M24%2021.6v6.2%22%20stroke=%22%23E0A526%22%20stroke-width=%221.7%22%20stroke-linecap=%22round%22/%3E%20%3C/svg%3E"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --hijau: #1F5C3F;
  --hijau-tua: #153F2C;
  --hijau-muda: #E4F0E8;
  --emas: #E0A526;
  --krem: #F4F7F4;
  --krem-2: #E8EFE9;
  --putih: #FFFFFF;
  --teks: #1E2B24;
  --redup: #6B7A70;
  --garis: #DCE5DE;
  --aman: #2F7D4F;
  --waspada: #B7791F;
  --bahaya: #B3382C;
  --bayangan: 0 1px 2px rgba(21, 63, 44, 0.06), 0 1px 8px rgba(21, 63, 44, 0.04);
}

.stApp { background: var(--krem); font-family: 'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; color: var(--teks); }
.stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button { font-family: inherit; }
#MainMenu, footer, [data-testid="stDecoration"] { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
/* Tombol buka/tutup menu sidebar harus selalu terlihat, terutama di HP. */
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { visibility: visible !important; display: flex !important; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button, [data-testid="collapsedControl"] button { color: var(--hijau-tua); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] { background: var(--hijau-tua); border-right: 0; }
section[data-testid="stSidebar"] * { color: #E3EEE6; }
[data-testid="stSidebarNav"]::before {
  content: "KelontongTrack";
  display: block; margin: 1.4rem 1rem 0.9rem; padding: 0.5rem 0 0.5rem 3.2rem; min-height: 2.5rem;
  background: url("__LOGO__") no-repeat left center / 2.5rem 2.5rem;
  font-size: 1.15rem; font-weight: 700; line-height: 1.5rem; letter-spacing: -0.01em; color: #FFFFFF;
}
[data-testid="stSidebarNav"] ul { padding: 0 0.6rem; }
[data-testid="stSidebarNav"] a { border-radius: 8px; padding-top: 0.15rem; padding-bottom: 0.15rem; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255, 255, 255, 0.07); }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255, 255, 255, 0.12); box-shadow: inset 3px 0 0 var(--emas); font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] * { color: #FFFFFF; }
.kt-status { margin: 1rem 1rem 0.2rem; padding: 0.6rem 0.8rem; border: 1px solid rgba(255, 255, 255, 0.14); border-radius: 10px; font-size: 0.78rem; line-height: 1.45; }
.kt-status small { display: block; margin-top: 0.2rem; opacity: 0.7; font-size: 0.72rem; }
.kt-titik { display: inline-block; width: 0.5rem; height: 0.5rem; border-radius: 50%; margin-right: 0.45rem; vertical-align: 1px; }
.kt-titik-ok { background: #5CD08A; }
.kt-titik-waspada { background: var(--emas); }

/* ---------- Judul halaman ---------- */
.kt-judul { display: flex; justify-content: space-between; align-items: flex-end; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.5rem; padding-bottom: 1rem; border-bottom: 1px solid var(--garis); }
.kt-judul h1 { margin: 0; padding: 0; font-size: 1.65rem; font-weight: 700; color: var(--hijau-tua); letter-spacing: -0.02em; line-height: 1.2; }
.kt-judul p { margin: 0.3rem 0 0; color: var(--redup); font-size: 0.93rem; }
.kt-tanggal { font-size: 0.8rem; font-weight: 500; color: var(--hijau); background: var(--hijau-muda); padding: 0.3rem 0.75rem; border-radius: 999px; white-space: nowrap; }

.kt-subjudul { font-size: 1rem; font-weight: 600; color: var(--hijau-tua); margin: 1.4rem 0 0.35rem; }
.kt-info { color: var(--redup); font-size: 0.86rem; margin: 0 0 0.6rem; }

/* ---------- Kartu ringkasan ---------- */
.kt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.9rem; margin: 0.2rem 0 1.6rem; }
.kt-kartu { display: flex; align-items: center; gap: 0.9rem; background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1rem 1.1rem; box-shadow: var(--bayangan); }
.kt-ikon { flex: 0 0 2.6rem; height: 2.6rem; display: flex; align-items: center; justify-content: center; border-radius: 10px; background: var(--hijau-muda); color: var(--hijau); }
.kt-kartu .kt-label { color: var(--redup); font-size: 0.82rem; font-weight: 500; }
.kt-kartu .kt-angka { color: var(--hijau-tua); font-size: 1.7rem; font-weight: 700; line-height: 1.2; font-variant-numeric: tabular-nums; }
.kt-kartu .kt-catatan { color: var(--redup); font-size: 0.76rem; }
.kt-nada-waspada { border-left: 3px solid var(--waspada); }
.kt-nada-waspada .kt-ikon { background: #FBEFD5; color: #8A5A0B; }
.kt-nada-waspada .kt-angka { color: #8A5A0B; }
.kt-nada-bahaya { border-left: 3px solid var(--bahaya); }
.kt-nada-bahaya .kt-ikon { background: #F7E0DC; color: var(--bahaya); }
.kt-nada-bahaya .kt-angka { color: var(--bahaya); }

/* ---------- Tabel ---------- */
.kt-tabel-bungkus { overflow-x: auto; background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; margin: 0.4rem 0 1.2rem; box-shadow: var(--bayangan); }
.kt-tabel { width: 100%; border-collapse: collapse; font-size: 0.875rem; color: var(--teks); }
.kt-tabel th { background: var(--krem-2); color: var(--hijau-tua); font-weight: 600; font-size: 0.8rem; text-align: left; padding: 0.7rem 0.95rem; white-space: nowrap; border-bottom: 1px solid var(--garis); }
.kt-tabel td { padding: 0.65rem 0.95rem; border-bottom: 1px solid #EDF2EE; vertical-align: middle; }
.kt-tabel tbody tr:last-child td { border-bottom: 0; }
.kt-tabel tbody tr:hover td { background: #F8FAF8; }
.kt-tabel .kt-kanan { text-align: right; font-variant-numeric: tabular-nums; }

.kt-lencana { display: inline-block; padding: 0.12rem 0.6rem; border-radius: 999px; font-size: 0.74rem; font-weight: 600; white-space: nowrap; }
.kt-aman { background: #E3F1E8; color: #1F5E3A; }
.kt-waspada { background: #FBEFD5; color: #8A5A0B; }
.kt-bahaya { background: #F7E0DC; color: var(--bahaya); }
.kt-netral { background: var(--krem-2); color: #5A6358; }

.kt-kosong { background: var(--putih); border: 1px dashed var(--garis); border-radius: 12px; padding: 1.6rem 1rem; text-align: center; color: var(--redup); font-size: 0.9rem; margin: 0.4rem 0 1.2rem; }

/* ---------- Form dan tombol ---------- */
[data-testid="stForm"] { background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1.4rem 1.4rem 1rem; box-shadow: var(--bayangan); }
/* Hanya tombol aksi utama yang berwarna. Tombol kecil bawaan (stepper, panah, kalender) dibiarkan polos. */
[data-testid="stFormSubmitButton"] button, button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--hijau); border: 0; border-radius: 10px; padding: 0.55rem 1.6rem; font-weight: 600;
  box-shadow: 0 1px 2px rgba(21, 63, 44, 0.25);
}
[data-testid="stFormSubmitButton"] button:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover { background: var(--hijau-tua); }
[data-testid="stFormSubmitButton"] button p, button[data-testid="stBaseButton-primaryFormSubmit"] p { color: #FFFFFF; }
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] { display: none; }
[data-testid="stExpander"] { background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; box-shadow: var(--bayangan); }

/* ---------- Peta rak ---------- */
.kt-denah { background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1rem; margin: 0.4rem 0 0.8rem; overflow-x: auto; box-shadow: var(--bayangan); }
.kt-rak { display: flex; align-items: stretch; gap: 0.6rem; margin-bottom: 0.7rem; }
.kt-rak:last-child { margin-bottom: 0; }
.kt-rak-nama { flex: 0 0 3.4rem; display: flex; align-items: center; justify-content: center; background: var(--hijau-tua); color: #FFFFFF; border-radius: 10px; font-weight: 700; font-size: 0.82rem; text-align: center; }
.kt-petak-baris { display: grid; gap: 0.5rem; flex: 1; }
.kt-petak { background: var(--krem); border: 1px solid var(--garis); border-radius: 10px; padding: 0.55rem 0.65rem; min-height: 5.4rem; font-size: 0.78rem; min-width: 0; }
.kt-petak .kt-kode { font-weight: 700; color: var(--hijau-tua); font-size: 0.84rem; }
.kt-petak .kt-isi { margin-top: 0.2rem; color: var(--teks); line-height: 1.4; }
.kt-petak .kt-isi div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kt-petak .kt-sisa { color: var(--redup); }
.kt-petak.kt-petak-kosong { background: transparent; border-style: dashed; }
.kt-petak.kt-petak-kosong .kt-kode { color: var(--redup); font-weight: 500; }
.kt-petak.kt-petak-perhatian { background: #FFFBF0; border-color: #E8CF94; box-shadow: inset 4px 0 0 var(--waspada); }
.kt-petak.kt-petak-cocok { background: var(--hijau); border-color: var(--hijau); box-shadow: none; }
.kt-petak.kt-petak-cocok .kt-kode, .kt-petak.kt-petak-cocok .kt-isi, .kt-petak.kt-petak-cocok .kt-sisa { color: #FFFFFF; }
.kt-legenda { display: flex; flex-wrap: wrap; gap: 1rem; font-size: 0.8rem; color: var(--redup); margin: 0 0 1.2rem; }
.kt-legenda span::before { content: ""; display: inline-block; width: 0.8rem; height: 0.8rem; border-radius: 3px; margin-right: 0.4rem; vertical-align: -1px; border: 1px solid var(--garis); background: var(--krem); }
.kt-legenda .kt-l-cocok::before { background: var(--hijau); border-color: var(--hijau); }
.kt-legenda .kt-l-perhatian::before { border-color: #E8CF94; box-shadow: inset 3px 0 0 var(--waspada); background: #FFFBF0; }
.kt-legenda .kt-l-kosong::before { background: transparent; border-style: dashed; }

/* ---------- Dashboard: sapaan, pintasan, grafik ---------- */
.kt-hero { background: linear-gradient(120deg, var(--hijau-tua) 0%, var(--hijau) 100%); color: #FFFFFF; border-radius: 16px; padding: 1.3rem 1.5rem; margin-bottom: 0.4rem; box-shadow: var(--bayangan); border-left: 5px solid var(--emas); }
.kt-hero-salam { font-size: 1.25rem; font-weight: 700; letter-spacing: -0.01em; }
.kt-hero-teks { margin-top: 0.25rem; font-size: 0.95rem; opacity: 0.92; line-height: 1.5; }
div[data-testid="stElementContainer"]:has(> [data-testid="stPageLink"]) { width: 100% !important; }
[data-testid="stPageLink"] { width: 100% !important; }
[data-testid="stPageLink"] a { display: flex; width: 100% !important; align-items: center; gap: 0.7rem; min-height: 3.6rem; padding: 0.8rem 1rem; background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; box-shadow: var(--bayangan); text-decoration: none; transition: border-color 0.15s, background 0.15s, transform 0.15s; }
[data-testid="stPageLink"] a:hover { border-color: var(--hijau); background: var(--hijau-muda); transform: translateY(-1px); }
[data-testid="stPageLink"] a p { margin: 0; color: var(--hijau-tua); font-weight: 600; font-size: 0.92rem; }
[data-testid="stPageLink"] a [data-testid="stIconMaterial"] { color: var(--hijau); font-size: 1.45rem; }
.kt-panel { background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; padding: 1rem 1.1rem; box-shadow: var(--bayangan); margin: 0.4rem 0 1.2rem; }
.kt-bar-baris { margin-bottom: 0.85rem; }
.kt-bar-baris:last-child { margin-bottom: 0; }
.kt-bar-label { display: flex; justify-content: space-between; gap: 0.6rem; font-size: 0.82rem; color: var(--teks); margin-bottom: 0.3rem; }
.kt-bar-label span:last-child { color: var(--redup); font-variant-numeric: tabular-nums; }
.kt-bar { height: 0.55rem; background: var(--krem-2); border-radius: 999px; overflow: hidden; }
.kt-bar-isi { height: 100%; background: var(--hijau); border-radius: 999px; }
.kt-langkah { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.9rem; margin: 0.4rem 0 1.2rem; }
.kt-langkah-item { display: flex; gap: 0.8rem; align-items: flex-start; background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; padding: 1rem 1.1rem; box-shadow: var(--bayangan); font-size: 0.88rem; }
.kt-langkah-item span { color: var(--redup); font-size: 0.82rem; }
.kt-nomor { flex: 0 0 1.8rem; height: 1.8rem; border-radius: 50%; background: var(--emas); color: var(--hijau-tua); font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; }

@media (max-width: 640px) {
  header[data-testid="stHeader"] { background: var(--krem); }
  .block-container { padding: 4.6rem 0.8rem 2.5rem; }
  .kt-judul h1 { font-size: 1.4rem; }
  .kt-kartu .kt-angka { font-size: 1.5rem; }
  [data-testid="stFormSubmitButton"] button { width: 100%; }
}
</style>
""".replace("__LOGO__", LOGO_URI)


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)
