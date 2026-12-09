# Panduan Deploy: Streamlit Community Cloud + database Neon (PostgreSQL)

Data (akun guru, kelas, jawaban siswa) disimpan di database Neon, bukan di file lokal, sehingga tidak hilang
saat aplikasi restart atau diperbarui.

## 1. Buat database di Neon (gratis)
1. Daftar di https://neon.tech lalu klik **Create project** (nama bebas, mis. `intelligent-stem`).
2. Di dashboard proyek, klik **Connect** dan salin **connection string** berbentuk
   `postgresql://user:password@ep-xxxx.region.aws.neon.tech/neondb?sslmode=require`.
3. Simpan string itu; ini seperti password, jangan dibagikan.

Tabel dibuat otomatis oleh aplikasi saat pertama kali dijalankan, jadi tidak perlu membuat tabel manual.

## 2. Unggah kode ke GitHub
1. Buat repositori baru di https://github.com (boleh **Private**).
2. Unggah seluruh isi folder `intelligent_stem` (`app.py`, `db.py`, `ui.py`, `model.py`, `bank.py`,
   `requirements.txt`, folder `.streamlit/config.toml`, dst.) agar `app.py` berada di akar repositori.
3. File `.gitignore` sudah disiapkan agar `secrets.toml` dan folder `data/` tidak ikut terunggah.

## 3. Deploy di Streamlit Community Cloud
1. Buka https://share.streamlit.io, login dengan GitHub, klik **Create app**.
2. Pilih repositori, branch `main`, dan **Main file path**: `app.py`.
3. Klik **Advanced settings** > **Secrets**, tempel:
   ```
   DATABASE_URL = "postgresql://user:password@ep-xxxx.region.aws.neon.tech/neondb?sslmode=require"
   ```
   (isi dengan connection string milikmu sendiri).
4. Klik **Deploy**. Tunggu beberapa menit sampai aplikasi aktif, lalu bagikan tautannya ke siswa.

## 4. Cek bahwa database terhubung
Daftarkan akun guru, buat kelas, lalu di Streamlit Cloud pilih **Reboot app**. Masuk lagi: akun dan
kelas harus masih ada. Jika hilang, `DATABASE_URL` belum terbaca (aplikasi diam-diam memakai SQLite).
Periksa penulisan Secrets.

## Catatan
- Database gratis Neon bisa "tidur" saat lama tidak dipakai; permintaan pertama setelahnya bisa lebih lambat
  beberapa detik. Aplikasi menyambung ulang otomatis.
- Tetap unduh laporan CSV dari Dashboard secara berkala sebagai cadangan.
- Alternatif Supabase: pakai connection string **Session pooler** (bukan *Direct connection*), karena koneksi
  langsungnya memakai IPv6 dan bisa gagal dari server cloud.
- Untuk uji di komputer dengan database yang sama: simpan `DATABASE_URL` di `.streamlit/secrets.toml`
  (lihat `secrets.toml.example`). Tanpa itu, aplikasi memakai SQLite lokal di folder `data/`.
