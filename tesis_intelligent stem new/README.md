# Intelligent STEM — Sistem Asesmen Diagnostik Adaptif Berbasis Intelligent Hybrid

Aplikasi web (Python + Streamlit) untuk mengidentifikasi kemampuan awal dan preferensi belajar (VAK) siswa,
mengelompokkan siswa dengan Gaussian Mixture Model (GMM), mengklasifikasikan profil dengan voting ensemble
(Decision Tree, Random Forest, Gradient Boosting), dan memberikan rekomendasi pembelajaran berdiferensiasi
sebagai pendukung keputusan guru.

## Struktur berkas

| Berkas | Isi |
|---|---|
| `app.py` | Antarmuka: halaman depan, portal siswa, portal guru |
| `bank.py` | Bank soal tes diagnostik, butir angket VAK, angket kepraktisan |
| `model.py` | Mesin Intelligent Hybrid, kriteria profil, rekomendasi, analisis instrumen |
| `db.py` | Penyimpanan data (PostgreSQL bila `DATABASE_URL` diisi, selain itu SQLite) dan data contoh |
| `ui.py` | Tema tampilan (CSS) dan komponen antarmuka |
| `.streamlit/config.toml` | Warna tema |

## Menjalankan di komputer

```bash
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`.

Untuk menaruh aplikasi secara online dengan database permanen, lihat `PANDUAN_DEPLOY.md`.

## Memulai

Aplikasi dimulai dalam keadaan kosong. Pada halaman depan klik **Masuk Guru**, buka tab **Daftar akun**,
buat akun guru, lalu buat kelas di menu **Kelas & Kode**.

## Alur penggunaan

**Guru**
1. Masuk Guru → buat kelas di menu **Kelas & Kode** → sistem membuat kode kelas.
2. Bagikan tautan aplikasi dan kode kelas kepada siswa.
3. Pantau hasil di **Dashboard**; lihat analisis di menu **Pengelompokan GMM**, **Validasi Profil**, dan **Klasifikasi & Voting**.
4. Tetapkan strategi akhir per siswa di **Keputusan Guru**.
5. Isi angket kepraktisan di **Evaluasi & Angket**; unduh laporan CSV di **Dashboard** atau **Data Siswa**.

**Siswa**
1. Buka tautan → **Mulai Asesmen** → isi kode kelas, nama, dan nomor absen.
2. Kerjakan asesmen kemampuan awal (10 soal adaptif).
3. Isi angket gaya belajar (15 pernyataan).
4. Lihat **Profil Belajar** dan **Rekomendasi**.

## Kriteria dan parameter

| Komponen | Ketentuan | Lokasi pengaturan |
|---|---|---|
| Asesmen adaptif | 10 soal; mulai level Sedang; benar → naik, salah → turun | `bank.py` (`JUMLAH_SOAL_SESI`, `LEVEL_AWAL`) |
| Skor kemampuan | 50% ketepatan jawaban + 50% rerata tingkat kesulitan soal yang dihadapi (0–100) | `db.py` (`skor_dari_detail`) |
| Kategori kemampuan | Rendah < 40; Sedang 40–69,9; Tinggi ≥ 70 | `model.py` (`BATAS_KEMAMPUAN`) |
| Gaya dominan | Dimensi VAK dengan rerata skor tertinggi | `app.py` (`siswa_vak`) |
| GMM | Fitur: skor, V, A, K (distandardisasi); K = 2–6 dan tipe kovarians dipilih dengan BIC terkecil | `model.py` (`jalankan_gmm`) |
| Klasifikasi | DT, RF, GB, soft voting; stratified k-fold (5); model dengan akurasi tertinggi dipilih | `model.py` (`evaluasi_klasifikasi`) |
| Minimal data analisis | 15 siswa lengkap | `model.py` (`MIN_DATA`) |
| Reliabilitas angket | Cronbach's alpha per dimensi | `model.py` (`cronbach_alpha`) |

Soal dan pernyataan angket dapat diganti dengan instrumen yang telah divalidasi melalui `bank.py`.

## Publikasi daring (Streamlit Community Cloud)

1. Unggah folder ini ke repositori GitHub.
2. Masuk ke share.streamlit.io → **New app** → pilih repositori, berkas utama `app.py`.
3. Tautan aplikasi dapat dibagikan kepada siswa.

Penyimpanan SQLite pada Streamlit Community Cloud dapat ter-reset saat aplikasi dimulai ulang.
Unduh laporan CSV secara berkala, atau gunakan basis data eksternal untuk pengambilan data jangka panjang.
