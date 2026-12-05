-- Jalankan sekali di Supabase: SQL Editor > New query > Run

create table if not exists public.kv_store (
    kunci      text primary key,
    nilai      jsonb not null,
    diperbarui timestamptz not null default now()
);

-- Aktifkan RLS tanpa policy: kunci publik (anon) tidak bisa membaca/menulis.
-- Aplikasi memakai service_role/secret key yang tersimpan di Streamlit Secrets
-- (hanya ada di server), sehingga tetap bisa mengakses tabel ini.
alter table public.kv_store enable row level security;
