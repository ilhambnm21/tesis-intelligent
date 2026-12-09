"""Penyimpanan data.

Otomatis memakai PostgreSQL (Neon / Supabase) bila `DATABASE_URL` tersedia
(di Streamlit Cloud: menu Secrets; di komputer lokal: variabel lingkungan atau .streamlit/secrets.toml).
Bila tidak ada, memakai SQLite lokal seperti sebelumnya, sehingga bisa dijalankan di komputer tanpa pengaturan tambahan.
"""
import hashlib
import json
import os
import random
import secrets
import sqlite3
import string
import threading
from datetime import datetime, timedelta, timezone

import numpy as np

from bank import ANGKET_VAK, SOAL, JUMLAH_SOAL_SESI, LEVEL_AWAL

try:
    import psycopg2
    import psycopg2.extras
    import psycopg2.pool
except ImportError:  # hanya perlu bila memakai PostgreSQL
    psycopg2 = None

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "intelligent_stem.db")

# Isi True hanya bila ingin menampilkan kelas berisi data simulasi untuk demonstrasi tampilan.
SEED_DEMO = False
DEMO_USER = "ilham"
DEMO_PASS = "guru123"

ZONA = timezone(timedelta(hours=7))  # WIB, agar waktu di server cloud (UTC) tetap sesuai waktu Indonesia


def _baca_url():
    u = os.environ.get("DATABASE_URL")
    if not u:
        try:
            import streamlit as st
            u = st.secrets.get("DATABASE_URL")
        except Exception:
            u = None
    return (str(u).strip() if u else "") or None


DATABASE_URL = _baca_url()
PAKAI_PG = bool(DATABASE_URL)
if PAKAI_PG and psycopg2 is None:
    raise RuntimeError("DATABASE_URL terisi tetapi paket psycopg2-binary belum terpasang (cek requirements.txt).")

ERR_UNIK = (sqlite3.IntegrityError,) + ((psycopg2.IntegrityError,) if psycopg2 else ())

_pool = None
_kunci = threading.Lock()


def _ambil_pg():
    """Ambil koneksi PostgreSQL dari pool; koneksi yang sudah putus (mis. database tidur) diganti otomatis."""
    global _pool
    with _kunci:
        if _pool is None:
            kw = {} if "sslmode" in DATABASE_URL else {"sslmode": "require"}
            _pool = psycopg2.pool.ThreadedConnectionPool(1, 10, DATABASE_URL, **kw)
    for _ in range(3):
        raw = _pool.getconn()
        try:
            if raw.closed:
                raise psycopg2.OperationalError("koneksi tertutup")
            with raw.cursor() as cur:
                cur.execute("SELECT 1")
            raw.rollback()
            return raw
        except psycopg2.Error:
            _pool.putconn(raw, close=True)
    return psycopg2.connect(DATABASE_URL, **({} if "sslmode" in DATABASE_URL else {"sslmode": "require"}))


def _bersih(p):
    return p.item() if isinstance(p, np.generic) else p


class _Koneksi:
    """Pembungkus tipis agar kode di bawah sama untuk SQLite dan PostgreSQL."""

    def __init__(self):
        self.pg = PAKAI_PG
        self.tutup = False
        if self.pg:
            self.raw = _ambil_pg()
        else:
            os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
            self.raw = sqlite3.connect(DB_PATH, check_same_thread=False)
            self.raw.row_factory = sqlite3.Row

    def execute(self, sql, params=()):
        params = tuple(_bersih(p) for p in params)
        if self.pg:
            cur = self.raw.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(sql.replace("?", "%s"), params)
            return cur
        return self.raw.execute(sql, params)

    def insert(self, sql, params):
        """INSERT dan kembalikan id baris baru."""
        if self.pg:
            return self.execute(sql + " RETURNING id", params).fetchone()["id"]
        return self.execute(sql, params).lastrowid

    def commit(self):
        self.raw.commit()

    def rollback(self):
        self.raw.rollback()

    def close(self):
        if self.tutup:
            return
        self.tutup = True
        if self.pg:
            try:
                self.raw.rollback()
            except Exception:
                pass
            _pool.putconn(self.raw)
        else:
            self.raw.close()

    def __del__(self):  # pengaman: kembalikan koneksi ke pool bila lupa ditutup
        try:
            self.close()
        except Exception:
            pass


def conn():
    return _Koneksi()


def _upsert(c, tabel, kunci, data):
    """INSERT, atau perbarui bila kunci sudah ada (sintaks sama untuk SQLite & PostgreSQL)."""
    kol = list(data)
    sql = (f"INSERT INTO {tabel}({','.join(kol)}) VALUES({','.join('?' * len(kol))}) "
           f"ON CONFLICT({kunci}) DO UPDATE SET " + ",".join(f"{k}=excluded.{k}" for k in kol if k != kunci))
    c.execute(sql, tuple(data.values()))


def now():
    return datetime.now(ZONA).strftime("%Y-%m-%d %H:%M")


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(8)
    h = hashlib.sha256((salt + pw).encode()).hexdigest()
    return f"{salt}${h}"


def cek_pw(pw, stored):
    salt, _ = stored.split("$", 1)
    return hash_pw(pw, salt) == stored


def _skema():
    pk = "SERIAL PRIMARY KEY" if PAKAI_PG else "INTEGER PRIMARY KEY"
    real = "DOUBLE PRECISION" if PAKAI_PG else "REAL"
    return [
        f"CREATE TABLE IF NOT EXISTS guru(id {pk}, nama TEXT, username TEXT UNIQUE, pw TEXT, sekolah TEXT)",
        f"CREATE TABLE IF NOT EXISTS kelas(id {pk}, guru_id INTEGER, nama TEXT, mapel TEXT, periode TEXT, "
        f"kode TEXT UNIQUE, dibuat TEXT)",
        f"CREATE TABLE IF NOT EXISTS siswa(id {pk}, kelas_id INTEGER, nama TEXT, absen INTEGER, dibuat TEXT, "
        f"UNIQUE(kelas_id, absen))",
        f"CREATE TABLE IF NOT EXISTS asesmen(siswa_id INTEGER PRIMARY KEY, skor {real}, benar INTEGER, "
        f"jumlah INTEGER, level_akhir INTEGER, detail TEXT, waktu TEXT)",
        f"CREATE TABLE IF NOT EXISTS vak(siswa_id INTEGER PRIMARY KEY, v {real}, a {real}, k {real}, "
        f"dominan TEXT, detail TEXT, waktu TEXT)",
        "CREATE TABLE IF NOT EXISTS keputusan(siswa_id INTEGER PRIMARY KEY, strategi TEXT, catatan TEXT, waktu TEXT)",
        f"CREATE TABLE IF NOT EXISTS aktivitas(id {pk}, kelas_id INTEGER, waktu TEXT, jenis TEXT, ket TEXT)",
        f"CREATE TABLE IF NOT EXISTS evaluasi(id {pk}, guru_id INTEGER, skor TEXT, saran TEXT, waktu TEXT)",
    ]


_siap = False


def init():
    """Membuat tabel bila belum ada. Hanya dijalankan sekali per proses agar tidak membebani database."""
    global _siap
    with _kunci:
        if _siap:
            return
    c = conn()
    try:
        for q in _skema():
            c.execute(q)
        c.commit()
        if SEED_DEMO and not c.execute("SELECT 1 FROM guru WHERE username=?", (DEMO_USER,)).fetchone():
            _seed(c)
    finally:
        c.close()
    with _kunci:
        _siap = True


# ---------------- guru & kelas ----------------
def daftar_guru(nama, username, pw, sekolah):
    c = conn()
    try:
        c.execute("INSERT INTO guru(nama,username,pw,sekolah) VALUES(?,?,?,?)",
                  (nama, username.strip().lower(), hash_pw(pw), sekolah))
        c.commit()
        return True
    except ERR_UNIK:
        c.rollback()
        return False
    finally:
        c.close()


def login_guru(username, pw):
    c = conn()
    r = c.execute("SELECT * FROM guru WHERE username=?", (username.strip().lower(),)).fetchone()
    c.close()
    return dict(r) if r and cek_pw(pw, r["pw"]) else None


def buat_kode(nama_kelas):
    pref = "".join(ch for ch in nama_kelas.upper() if ch.isalnum())[:4] or "KLS"
    acak = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"{pref}-{acak}"


def buat_kelas(guru_id, nama, mapel, periode, kode=None):
    c = conn()
    while True:
        k = kode or buat_kode(nama)
        try:
            kid = c.insert("INSERT INTO kelas(guru_id,nama,mapel,periode,kode,dibuat) VALUES(?,?,?,?,?,?)",
                           (guru_id, nama, mapel, periode, k, now()))
            c.commit()
            break
        except ERR_UNIK:
            c.rollback()
            kode = None
    c.close()
    return kid, k


def kelas_guru(guru_id):
    c = conn()
    rows = c.execute(
        """SELECT k.*, (SELECT COUNT(*) FROM siswa s WHERE s.kelas_id=k.id) AS n_siswa
           FROM kelas k WHERE guru_id=? ORDER BY id""", (guru_id,)).fetchall()
    c.close()
    return [dict(r) for r in rows]


def ganti_kode(kelas_id, nama):
    c = conn()
    while True:
        k = buat_kode(nama)
        try:
            c.execute("UPDATE kelas SET kode=? WHERE id=?", (k, kelas_id))
            c.commit()
            break
        except ERR_UNIK:
            c.rollback()
            continue
    c.close()
    return k


def hapus_kelas(kelas_id):
    c = conn()
    for t in ("asesmen", "vak", "keputusan"):
        c.execute(f"DELETE FROM {t} WHERE siswa_id IN (SELECT id FROM siswa WHERE kelas_id=?)", (kelas_id,))
    c.execute("DELETE FROM siswa WHERE kelas_id=?", (kelas_id,))
    c.execute("DELETE FROM aktivitas WHERE kelas_id=?", (kelas_id,))
    c.execute("DELETE FROM kelas WHERE id=?", (kelas_id,))
    c.commit()
    c.close()


def kelas_by_kode(kode):
    c = conn()
    r = c.execute("SELECT * FROM kelas WHERE kode=?", (kode.strip().upper(),)).fetchone()
    c.close()
    return dict(r) if r else None


# ---------------- siswa ----------------
def masuk_siswa(kelas_id, nama, absen):
    """Mengembalikan (siswa, pesan_error)."""
    c = conn()
    r = c.execute("SELECT * FROM siswa WHERE kelas_id=? AND absen=?", (kelas_id, absen)).fetchone()
    if r:
        c.close()
        if r["nama"].strip().lower() != nama.strip().lower():
            return None, "Nomor absen ini sudah dipakai siswa lain. Periksa kembali nomor absenmu."
        return dict(r), None
    sid = c.insert("INSERT INTO siswa(kelas_id,nama,absen,dibuat) VALUES(?,?,?,?)",
                   (kelas_id, nama.strip().title(), absen, now()))
    c.commit()
    log(kelas_id, "Masuk", f"{nama.strip().title()} bergabung ke kelas", c)
    c.commit()
    r = c.execute("SELECT * FROM siswa WHERE id=?", (sid,)).fetchone()
    c.close()
    return dict(r), None


def simpan_asesmen(siswa_id, kelas_id, nama, skor, benar, jumlah, level_akhir, detail):
    c = conn()
    _upsert(c, "asesmen", "siswa_id", dict(siswa_id=siswa_id, skor=skor, benar=benar, jumlah=jumlah,
                                           level_akhir=level_akhir, detail=json.dumps(detail), waktu=now()))
    log(kelas_id, "Asesmen", f"{nama} menyelesaikan asesmen (skor {skor:.0f})", c)
    c.commit()
    c.close()


def simpan_vak(siswa_id, kelas_id, nama, v, a, k, dominan, detail):
    c = conn()
    _upsert(c, "vak", "siswa_id", dict(siswa_id=siswa_id, v=v, a=a, k=k, dominan=dominan,
                                       detail=json.dumps(detail), waktu=now()))
    log(kelas_id, "Angket VAK", f"{nama} mengisi angket preferensi belajar", c)
    c.commit()
    c.close()


def status_siswa(siswa_id):
    c = conn()
    a = c.execute("SELECT * FROM asesmen WHERE siswa_id=?", (siswa_id,)).fetchone()
    v = c.execute("SELECT * FROM vak WHERE siswa_id=?", (siswa_id,)).fetchone()
    k = c.execute("SELECT * FROM keputusan WHERE siswa_id=?", (siswa_id,)).fetchone()
    c.close()
    return (dict(a) if a else None, dict(v) if v else None, dict(k) if k else None)


def data_kelas(kelas_id):
    """Data gabungan siswa + asesmen + VAK + keputusan untuk satu kelas."""
    import pandas as pd
    c = conn()
    cur = c.execute(
        """SELECT s.id AS siswa_id, s.absen, s.nama, a.skor, a.benar, a.jumlah, a.level_akhir,
                  a.detail AS detail_asesmen, v.v, v.a, v.k, v.dominan, v.detail AS detail_vak,
                  kp.strategi AS keputusan, kp.catatan
           FROM siswa s
           LEFT JOIN asesmen a ON a.siswa_id=s.id
           LEFT JOIN vak v ON v.siswa_id=s.id
           LEFT JOIN keputusan kp ON kp.siswa_id=s.id
           WHERE s.kelas_id=? ORDER BY s.absen""", (kelas_id,))
    kolom = [d[0] for d in cur.description]
    rows = [tuple(dict(r).values()) for r in cur.fetchall()]
    c.close()
    return pd.DataFrame.from_records(rows, columns=kolom, coerce_float=True)


def simpan_keputusan(siswa_id, kelas_id, strategi, catatan, nama):
    c = conn()
    _upsert(c, "keputusan", "siswa_id", dict(siswa_id=siswa_id, strategi=strategi, catatan=catatan, waktu=now()))
    log(kelas_id, "Keputusan Guru", f"Strategi untuk {nama}: {strategi}", c)
    c.commit()
    c.close()


def log(kelas_id, jenis, ket, c=None):
    own = c is None
    c = c or conn()
    c.execute("INSERT INTO aktivitas(kelas_id,waktu,jenis,ket) VALUES(?,?,?,?)", (kelas_id, now(), jenis, ket))
    if own:
        c.commit()
        c.close()


def aktivitas(kelas_id, n=6):
    c = conn()
    rows = c.execute("SELECT waktu,jenis,ket FROM aktivitas WHERE kelas_id=? ORDER BY id DESC LIMIT ?",
                     (kelas_id, n)).fetchall()
    c.close()
    return [dict(r) for r in rows]


def simpan_evaluasi(guru_id, skor, saran):
    c = conn()
    c.execute("INSERT INTO evaluasi(guru_id,skor,saran,waktu) VALUES(?,?,?,?)",
              (guru_id, json.dumps(skor), saran, now()))
    c.commit()
    c.close()


def evaluasi_semua():
    c = conn()
    rows = c.execute("SELECT * FROM evaluasi ORDER BY id").fetchall()
    c.close()
    return [dict(r) for r in rows]


# ---------------- data contoh ----------------
NAMA_DEPAN = ["Adi", "Bima", "Citra", "Dewi", "Eka", "Fajar", "Gita", "Hana", "Indra", "Joko", "Kirana", "Laras",
              "Made", "Nanda", "Oki", "Putri", "Rizki", "Salsa", "Tegar", "Umi", "Vina", "Wahyu", "Yoga", "Zahra",
              "Arif", "Bunga", "Dimas", "Fitri", "Galih", "Intan", "Kevin", "Lina", "Nabila", "Raka", "Sinta",
              "Tari", "Wulan", "Yusuf", "Alya", "Bayu"]
NAMA_BELAKANG = ["Pratama", "Saputra", "Lestari", "Wibowo", "Rahmawati", "Nugroho", "Kusuma", "Hidayat",
                 "Permata", "Santoso", "Utami", "Setiawan", "Anggraini", "Purnomo", "Maharani"]


def _simulasi_asesmen(theta, rng):
    used, detail, level = set(), [], LEVEL_AWAL
    for _ in range(JUMLAH_SOAL_SESI):
        pilihan = [s for s in SOAL if s["level"] == level and s["id"] not in used] or \
                  sorted([s for s in SOAL if s["id"] not in used], key=lambda s: abs(s["level"] - level))
        s = pilihan[0] if pilihan[0]["level"] != level else pilihan[int(rng.integers(len(pilihan)))]
        used.add(s["id"])
        p = 1 / (1 + np.exp(-(theta - (s["level"] - 2) * 1.1)))
        benar = bool(rng.random() < p)
        detail.append({"id": s["id"], "level": s["level"], "benar": benar})
        level = min(3, level + 1) if benar else max(1, level - 1)
    return detail, level


def skor_dari_detail(detail):
    """Skor kemampuan adaptif (0–100) = 50% ketepatan jawaban + 50% rerata tingkat kesulitan soal yang dihadapi."""
    ketepatan = sum(d["benar"] for d in detail) / len(detail)
    tingkat = (np.mean([d["level"] for d in detail]) - 1) / 2
    return round(float(50 * ketepatan + 50 * tingkat), 1)


def _seed(c):
    rng = random.Random(42)
    nrng = np.random.default_rng(42)
    gid = c.insert("INSERT INTO guru(nama,username,pw,sekolah) VALUES(?,?,?,?)",
                   ("Ilham", DEMO_USER, hash_pw(DEMO_PASS), "SMP Negeri 3 Pedan"))
    kid = c.insert("INSERT INTO kelas(guru_id,nama,mapel,periode,kode,dibuat) VALUES(?,?,?,?,?,?)",
                   (gid, "Kelas 8A", "Informatika", "Ganjil 2026", "INF8A-DEMO", now()))
    t0 = datetime.now() - timedelta(days=12)
    # tiga kelompok latar: kemampuan rendah-kinestetik, sedang-auditori, tinggi-visual (dengan variasi)
    pola = [(-1.4, (2.9, 3.0, 4.1)), (0.1, (3.2, 4.0, 3.2)), (1.5, (4.2, 3.1, 3.0))]
    for i in range(110):
        theta_c, (mv, ma, mk) = pola[i % 3] if rng.random() > 0.15 else pola[rng.randrange(3)]
        theta = theta_c + nrng.normal(0, 0.6)
        nama = f"{rng.choice(NAMA_DEPAN)} {rng.choice(NAMA_BELAKANG)}"
        waktu = (t0 + timedelta(minutes=97 * i)).strftime("%Y-%m-%d %H:%M")
        sid = c.insert("INSERT INTO siswa(kelas_id,nama,absen,dibuat) VALUES(?,?,?,?)",
                       (kid, nama, i + 1, waktu))
        if i < 98:  # 98 dari 110 siswa sudah menyelesaikan asesmen
            detail, lv = _simulasi_asesmen(theta, nrng)
            skor = skor_dari_detail(detail)
            c.execute("INSERT INTO asesmen VALUES(?,?,?,?,?,?,?)",
                      (sid, skor, sum(d["benar"] for d in detail), len(detail), lv, json.dumps(detail), waktu))
            jaw = {}
            for b in ANGKET_VAK:
                m = {"V": mv, "A": ma, "K": mk}[b["dim"]]
                jaw[b["id"]] = int(np.clip(round(nrng.normal(m, 0.7)), 1, 5))
            v, a, k = (np.mean([jaw[b["id"]] for b in ANGKET_VAK if b["dim"] == d]) for d in "VAK")
            dom = "VAK"[int(np.argmax([v, a, k]))]
            c.execute("INSERT INTO vak VALUES(?,?,?,?,?,?,?)", (sid, v, a, k, dom, json.dumps(jaw), waktu))
    c.execute("INSERT INTO aktivitas(kelas_id,waktu,jenis,ket) VALUES(?,?,?,?)",
              (kid, now(), "Data contoh", "Kelas contoh dengan 110 siswa disiapkan"))
    c.commit()
