"""Tema visual: maroon, cream, dan putih."""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --maroon: #7A1F2B;
  --maroon-tua: #561520;
  --cream: #FAF3E6;
  --cream-2: #F2E7D2;
  --putih: #FFFFFF;
  --teks: #2A1A1D;
  --redup: #7B6A66;
  --garis: #E6D9BF;
  --aman: #2F7D4F;
  --waspada: #B7791F;
}

.stApp { background: var(--cream); font-family: 'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', sans-serif; }
.stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button { font-family: inherit; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] { background: var(--maroon-tua); }
section[data-testid="stSidebar"] * { color: var(--cream); }
[data-testid="stSidebarNav"]::before {
  content: "KelontongTrack";
  display: block; padding: 1.4rem 1.1rem 0.6rem;
  font-size: 1.3rem; font-weight: 700; letter-spacing: -0.01em; color: var(--cream);
}
[data-testid="stSidebarNav"] a { border-radius: 10px; }
[data-testid="stSidebarNav"] a:hover { background: rgba(250, 243, 230, 0.10); }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(250, 243, 230, 0.18); font-weight: 600; }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { opacity: 0.75; }

/* ---------- Judul halaman ---------- */
.kt-judul { margin-bottom: 1.4rem; }
.kt-judul h1 { margin: 0; padding: 0; font-size: 1.7rem; font-weight: 700; color: var(--maroon-tua); letter-spacing: -0.015em; }
.kt-judul p { margin: 0.3rem 0 0; color: var(--redup); font-size: 0.95rem; }

/* ---------- Kartu ringkasan ---------- */
.kt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.9rem; margin: 0.2rem 0 1.6rem; }
.kt-kartu { background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1rem 1.1rem; }
.kt-kartu .kt-label { color: var(--redup); font-size: 0.85rem; font-weight: 500; }
.kt-kartu .kt-angka { color: var(--maroon-tua); font-size: 2rem; font-weight: 700; line-height: 1.15; margin: 0.25rem 0 0.1rem; font-variant-numeric: tabular-nums; }
.kt-kartu .kt-catatan { color: var(--redup); font-size: 0.8rem; }
.kt-kartu.kt-peringatan { background: var(--maroon); border-color: var(--maroon); }
.kt-kartu.kt-peringatan .kt-label, .kt-kartu.kt-peringatan .kt-catatan { color: #F3DADD; }
.kt-kartu.kt-peringatan .kt-angka { color: var(--putih); }

/* ---------- Tabel ---------- */
.kt-tabel-bungkus { overflow-x: auto; background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; margin: 0.4rem 0 1.2rem; }
.kt-tabel { width: 100%; border-collapse: collapse; font-size: 0.9rem; color: var(--teks); }
.kt-tabel th { background: var(--maroon); color: var(--cream); font-weight: 600; text-align: left; padding: 0.65rem 0.9rem; white-space: nowrap; }
.kt-tabel td { padding: 0.6rem 0.9rem; border-bottom: 1px solid #F0E6D2; vertical-align: middle; }
.kt-tabel tr:last-child td { border-bottom: 0; }
.kt-tabel tbody tr:nth-child(even) td { background: #FFFBF3; }
.kt-tabel .kt-kanan { text-align: right; font-variant-numeric: tabular-nums; }

.kt-lencana { display: inline-block; padding: 0.12rem 0.6rem; border-radius: 999px; font-size: 0.76rem; font-weight: 600; white-space: nowrap; }
.kt-aman { background: #E3F1E8; color: #1F5E3A; }
.kt-waspada { background: #FBEFD5; color: #8A5A0B; }
.kt-bahaya { background: #F6DDE0; color: var(--maroon); }
.kt-netral { background: var(--cream-2); color: #5C4B47; }

.kt-kosong { background: var(--putih); border: 1px dashed var(--garis); border-radius: 12px; padding: 1.6rem 1rem; text-align: center; color: var(--redup); margin: 0.4rem 0 1.2rem; }

.kt-subjudul { font-size: 1.05rem; font-weight: 600; color: var(--maroon-tua); margin: 1.2rem 0 0.2rem; }
.kt-info { color: var(--redup); font-size: 0.88rem; margin: 0 0 0.6rem; }

/* ---------- Form dan tombol ---------- */
[data-testid="stForm"] { background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1.2rem 1.2rem 0.6rem; }
[data-testid="stForm"] button, .stButton > button {
  background: var(--maroon); color: var(--putih); border: 0; border-radius: 10px; font-weight: 600; padding: 0.55rem 1.4rem;
}
[data-testid="stForm"] button:hover, .stButton > button:hover { background: var(--maroon-tua); color: var(--putih); }
[data-testid="stForm"] button p, .stButton > button p { color: var(--putih); }
[data-testid="stExpander"] { background: var(--putih); border: 1px solid var(--garis); border-radius: 12px; }

/* ---------- Peta rak ---------- */
.kt-denah { background: var(--putih); border: 1px solid var(--garis); border-radius: 14px; padding: 1rem; margin: 0.4rem 0 0.8rem; overflow-x: auto; }
.kt-rak { display: flex; align-items: stretch; gap: 0.6rem; margin-bottom: 0.7rem; }
.kt-rak:last-child { margin-bottom: 0; }
.kt-rak-nama { flex: 0 0 3.4rem; display: flex; align-items: center; justify-content: center; background: var(--maroon-tua); color: var(--cream); border-radius: 10px; font-weight: 700; font-size: 0.85rem; text-align: center; }
.kt-petak-baris { display: grid; gap: 0.5rem; flex: 1; }
.kt-petak { background: #FFFBF3; border: 1px solid var(--garis); border-radius: 10px; padding: 0.55rem 0.65rem; min-height: 5.4rem; font-size: 0.8rem; min-width: 0; }
.kt-petak .kt-kode { font-weight: 700; color: var(--maroon-tua); font-size: 0.85rem; }
.kt-petak .kt-isi { margin-top: 0.2rem; color: var(--teks); line-height: 1.4; }
.kt-petak .kt-isi div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kt-petak .kt-sisa { color: var(--redup); }
.kt-petak.kt-petak-kosong { background: transparent; border-style: dashed; }
.kt-petak.kt-petak-kosong .kt-kode { color: var(--redup); font-weight: 500; }
.kt-petak.kt-petak-perhatian { border-color: var(--waspada); box-shadow: inset 4px 0 0 var(--waspada); }
.kt-petak.kt-petak-cocok { background: var(--maroon); border-color: var(--maroon); box-shadow: none; }
.kt-petak.kt-petak-cocok .kt-kode, .kt-petak.kt-petak-cocok .kt-isi, .kt-petak.kt-petak-cocok .kt-sisa { color: var(--putih); }
.kt-legenda { display: flex; flex-wrap: wrap; gap: 1rem; font-size: 0.8rem; color: var(--redup); margin: 0 0 1.2rem; }
.kt-legenda span::before { content: ""; display: inline-block; width: 0.8rem; height: 0.8rem; border-radius: 3px; margin-right: 0.4rem; vertical-align: -1px; border: 1px solid var(--garis); background: #FFFBF3; }
.kt-legenda .kt-l-cocok::before { background: var(--maroon); border-color: var(--maroon); }
.kt-legenda .kt-l-perhatian::before { border-color: var(--waspada); box-shadow: inset 3px 0 0 var(--waspada); }
.kt-legenda .kt-l-kosong::before { background: transparent; border-style: dashed; }

@media (max-width: 640px) {
  .block-container { padding: 1.2rem 0.8rem 2.5rem; }
  .kt-judul h1 { font-size: 1.4rem; }
  .kt-kartu .kt-angka { font-size: 1.6rem; }
  [data-testid="stForm"] button { width: 100%; }
}
</style>
"""


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)
