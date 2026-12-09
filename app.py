"""Intelligent STEM — Sistem Asesmen Diagnostik Adaptif Berbasis Intelligent Hybrid."""
import json
import random
import time

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import db
import model as M
import ui
from bank import (ANGKET_KEPRAKTISAN, ANGKET_VAK, DIM_NAMA, JUMLAH_SOAL_SESI, LEVEL_AWAL, LEVEL_NAMA,
                  SKALA_LIKERT, SOAL)

st.set_page_config(page_title="Intelligent STEM – Asesmen Diagnostik Adaptif", page_icon="🧠", layout="wide")
db.init()
ui.inject()

ss = st.session_state
ss.setdefault("view", "landing")      # landing | login_siswa | login_guru | siswa | guru
ss.setdefault("page", None)

SOAL_BY_ID = {s["id"]: s for s in SOAL}
PLOT_CFG = {"displayModeBar": False}


def go_to(view, page=None):
    ss.view, ss.page = view, page
    st.rerun()


def layout_fig(fig, h=300):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Plus Jakarta Sans, Source Sans Pro, Helvetica, Arial, sans-serif", color="#1E1B4B"),
                      legend=dict(orientation="h", y=-0.15))
    return fig


# =====================================================================
# LANDING
# =====================================================================
def landing():
    ui.hide_sidebar()
    c1, c2 = st.columns([5, 1])
    with c1:
        st.markdown('<div class="nav"><div class="brand"><div class="logo">🧠</div><div><div class="t1">Intelligent STEM</div>'
                    '<div class="t2">Adaptive Diagnostic Assessment</div></div></div></div>', unsafe_allow_html=True)
    with c2:
        st.write("")
        if st.button("Masuk Guru", type="primary", use_container_width=True, key="nav_guru"):
            go_to("login_guru")

    st.markdown(
        f'<div class="hero"><div style="flex:1.2"><span class="chip">✦ AI-Powered Learning Assessment</span>'
        f'<h1>Sistem Asesmen<br>Diagnostik Adaptif</h1>'
        f'<p>Berbasis <b>Intelligent Hybrid</b> untuk personalisasi pembelajaran STEM di SMP.</p></div>'
        f'<div style="flex:1;text-align:center">{ui.HERO_SVG}</div></div>', unsafe_allow_html=True)
    st.write("")

    a, b = st.columns(2, gap="large")
    with a:
        with st.container(key="card_siswa"):
            st.markdown('<div class="role-card"><div class="ill" style="background:#DBEAFE">🧑‍🎓</div><div>'
                        '<h3>Untuk Siswa</h3><p>Kerjakan asesmen dan kenali profil belajarmu. '
                        'Masuk dengan kode kelas dari gurumu.</p></div></div>', unsafe_allow_html=True)
            st.write("")
            if st.button("Mulai Asesmen  →", type="primary", key="mulai_siswa"):
                go_to("login_siswa")
    with b:
        with st.container(key="card_guru"):
            st.markdown('<div class="role-card"><div class="ill" style="background:#EDE9FE">👩‍🏫</div><div>'
                        '<h3>Untuk Guru</h3><p>Analisis hasil, profil siswa, dan rekomendasi pembelajaran '
                        'berdiferensiasi.</p></div></div>', unsafe_allow_html=True)
            st.write("")
            if st.button("Masuk Dashboard  →", type="primary", key="mulai_guru"):
                go_to("login_guru")

    st.write("")
    with st.container(key="card_fitur"):
        cols = st.columns(len(ui.FITUR_LANDING))
        for col, (ic, t, d) in zip(cols, ui.FITUR_LANDING):
            col.markdown(f'<div class="feat"><div class="fi">{ic}</div><div><div class="ft">{t}</div>'
                         f'<div class="fd">{d}</div></div></div>', unsafe_allow_html=True)


# =====================================================================
# LOGIN
# =====================================================================
def login_siswa():
    ui.hide_sidebar()
    if st.button("← Kembali ke beranda", key="back1"):
        go_to("landing")
    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        with st.container(key="card_login_siswa"):
            st.markdown('<div style="text-align:center;font-size:52px">🧑‍🎓</div>'
                        '<h2 style="text-align:center;margin:.2rem 0">Masuk sebagai Siswa</h2>'
                        '<p style="text-align:center;color:#64748B">Masukkan kode kelas yang diberikan gurumu.</p>',
                        unsafe_allow_html=True)
            with st.form("f_siswa"):
                kode = st.text_input("Kode kelas", placeholder="Contoh: INF8A-7K2Q").strip().upper()
                nama = st.text_input("Nama lengkap")
                absen = st.number_input("Nomor absen", min_value=1, max_value=999, step=1, value=None)
                ok = st.form_submit_button("Masuk", use_container_width=True)
            if ok:
                if not kode or not nama.strip() or not absen:
                    st.error("Lengkapi kode kelas, nama, dan nomor absen.")
                    return
                kelas = db.kelas_by_kode(kode)
                if not kelas:
                    st.error("Kode kelas tidak ditemukan. Tanyakan kembali kode kelas kepada gurumu.")
                    return
                siswa, err = db.masuk_siswa(kelas["id"], nama, int(absen))
                if err:
                    st.error(err)
                    return
                ss.siswa, ss.kelas_siswa = siswa, kelas
                go_to("siswa", "Beranda")


def login_guru():
    ui.hide_sidebar()
    if st.button("← Kembali ke beranda", key="back2"):
        go_to("landing")
    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        with st.container(key="card_login_guru"):
            st.markdown('<div style="text-align:center;font-size:52px">👩‍🏫</div>'
                        '<h2 style="text-align:center;margin:.2rem 0">Portal Guru</h2>', unsafe_allow_html=True)
            t1, t2 = st.tabs(["Masuk", "Daftar akun"])
            with t1:
                with st.form("f_guru"):
                    u = st.text_input("Username")
                    p = st.text_input("Kata sandi", type="password")
                    ok = st.form_submit_button("Masuk", use_container_width=True)
                if ok:
                    g = db.login_guru(u, p)
                    if g:
                        ss.guru = g
                        go_to("guru", "Dashboard")
                    st.error("Username atau kata sandi salah.")
            with t2:
                with st.form("f_daftar"):
                    n = st.text_input("Nama guru")
                    s = st.text_input("Sekolah", value="SMP Negeri 3 Pedan")
                    u2 = st.text_input("Username baru")
                    p2 = st.text_input("Kata sandi baru", type="password")
                    ok2 = st.form_submit_button("Daftar", use_container_width=True)
                if ok2:
                    if not (n and u2 and len(p2) >= 6):
                        st.error("Lengkapi data; kata sandi minimal 6 karakter.")
                    elif db.daftar_guru(n, u2, p2, s):
                        st.success("Akun berhasil dibuat. Silakan masuk.")
                    else:
                        st.error("Username sudah digunakan.")


# =====================================================================
# ANALISIS (cache)
# =====================================================================
@st.cache_data(show_spinner="Menjalankan analisis Intelligent Hybrid…")
def analisis(df_olah):
    if len(df_olah) < M.MIN_DATA:
        return None
    g = M.jalankan_gmm(df_olah)
    interp = M.interpretasi_klaster(g["data"])
    klas = M.evaluasi_klasifikasi(g["data"])
    return {"gmm": g, "interp": interp, "klas": klas}


def analisis_kelas(kelas_id):
    df = db.data_kelas(kelas_id)
    olah = M.siap_olah(df)[["siswa_id", "absen", "nama", "skor", "v", "a", "k", "dominan"]].reset_index(drop=True)
    return df, olah, analisis(olah)


# =====================================================================
# PORTAL SISWA
# =====================================================================
SISWA_MENU = [("🏠", "Beranda"), ("📝", "Asesmen"), ("🎧", "Angket Gaya Belajar"),
              ("👤", "Profil Belajar"), ("💡", "Rekomendasi")]


def sidebar_nav(menu, prefix, sections=None):
    sections = sections or {}
    for ic, nama in menu:
        if nama in sections:
            st.sidebar.markdown(f'<div class="sb-section">{sections[nama]}</div>', unsafe_allow_html=True)
        if st.sidebar.button(f"{ic}  {nama}", key=f"{prefix}_{nama}",
                             type="primary" if ss.page == nama else "secondary", use_container_width=True):
            ss.page = nama
            st.rerun()


def portal_siswa():
    s, kelas = ss.siswa, ss.kelas_siswa
    ui.sidebar_brand("Student Portal")
    sidebar_nav(SISWA_MENU, "s")
    ui.sidebar_user(s["nama"], f"{kelas['nama']} · Absen {s['absen']}")
    if st.sidebar.button("↩  Keluar", key="s_out"):
        for k in ("siswa", "kelas_siswa", "tes"):
            ss.pop(k, None)
        go_to("landing")

    ases, vak, kep = db.status_siswa(s["id"])
    page = ss.page or "Beranda"
    if page == "Beranda":
        siswa_beranda(s, kelas, ases, vak)
    elif page == "Asesmen":
        siswa_asesmen(s, kelas, ases)
    elif page == "Angket Gaya Belajar":
        siswa_vak(s, kelas, vak)
    elif page == "Profil Belajar":
        siswa_profil(s, kelas, ases, vak)
    elif page == "Rekomendasi":
        siswa_rekomendasi(ases, vak, kep)


def siswa_beranda(s, kelas, ases, vak):
    ui.page_title(f"Halo, {s['nama'].split()[0]}! 👋", f"{kelas['mapel']} · {kelas['nama']} · {kelas['periode']}")
    st.write("")
    c1, c2 = st.columns([1.5, 1], gap="large")
    with c1:
        with st.container(key="card_langkah"):
            st.markdown("#### Langkah yang perlu kamu selesaikan")
            langkah = [("Asesmen Kemampuan Awal", f"{JUMLAH_SOAL_SESI} soal adaptif Informatika", ases is not None, "Asesmen"),
                       ("Angket Gaya Belajar", f"{len(ANGKET_VAK)} pernyataan tentang cara belajarmu", vak is not None,
                        "Angket Gaya Belajar"),
                       ("Lihat Profil & Rekomendasi", "Kenali cara belajar yang paling cocok untukmu",
                        ases is not None and vak is not None, "Profil Belajar")]
            for i, (t, d, done, tujuan) in enumerate(langkah, 1):
                warna = "#22C55E" if done else "#4F46E5"
                status = "✓ Selesai" if done else "Belum"
                a, b = st.columns([4, 1.2])
                a.markdown(f'<div class="step"><div class="no" style="background:{warna}">{"✓" if done else i}</div>'
                           f'<div><b>{t}</b><br><span style="color:#64748B;font-size:.85rem">{d} · {status}</span></div></div>',
                           unsafe_allow_html=True)
                with b:
                    st.write("")
                    if st.button("Buka" if done else "Mulai", key=f"go_{i}", type="secondary" if done else "primary",
                                 use_container_width=True):
                        ss.page = tujuan
                        st.rerun()
    with c2:
        with st.container(key="card_tips"):
            st.markdown("#### 💡 Tips")
            st.markdown('<ul class="tips"><li>Kerjakan sendiri dengan jujur agar hasilnya tepat.</li>'
                        '<li>Tingkat kesulitan soal menyesuaikan jawabanmu.</li>'
                        '<li>Pada angket, tidak ada jawaban benar atau salah.</li>'
                        '<li>Hasilmu membantu guru menyiapkan pembelajaran yang sesuai untukmu.</li></ul>',
                        unsafe_allow_html=True)


def pilih_soal(tes):
    level = tes["level"]
    sisa = [s for s in SOAL if s["id"] not in tes["used"]]
    sama = [s for s in sisa if s["level"] == level]
    if sama:
        return random.choice(sama)["id"]
    return sorted(sisa, key=lambda s: abs(s["level"] - level))[0]["id"]


def siswa_asesmen(s, kelas, ases):
    if ases:
        ui.page_title("Asesmen Kemampuan Awal Informatika", "Kamu sudah menyelesaikan asesmen ini.")
        st.write("")
        c = st.columns(3)
        with c[0]:
            ui.metric("✅", f"{ases['benar']}/{ases['jumlah']}", "Jawaban benar", "#DCFCE7")
        with c[1]:
            ui.metric("📊", f"{ases['skor']:.0f}", "Skor kemampuan awal")
        with c[2]:
            ui.metric("🎯", M.kategori_kemampuan(ases["skor"]), "Kategori kemampuan", "#FEF3C7")
        st.write("")
        if st.button("Lanjut ke Angket Gaya Belajar  →", type="primary"):
            ss.page = "Angket Gaya Belajar"
            st.rerun()
        return

    if "tes" not in ss:
        ss.tes = {"level": LEVEL_AWAL, "used": [], "detail": [], "mulai": time.time()}
        ss.tes["cur"] = pilih_soal(ss.tes)
    tes = ss.tes
    no = len(tes["detail"]) + 1
    soal = SOAL_BY_ID[tes["cur"]]

    h1, h2 = st.columns([3, 1.3])
    with h1:
        ui.page_title("Asesmen Kemampuan Awal Informatika")
    with h2:
        st.markdown(f'<div style="font-size:.85rem;color:#64748B;text-align:right">Soal {no} dari {JUMLAH_SOAL_SESI} · '
                    f'{int((no - 1) / JUMLAH_SOAL_SESI * 100)}%</div>', unsafe_allow_html=True)
        st.progress((no - 1) / JUMLAH_SOAL_SESI)
    st.write("")
    c1, c2 = st.columns([2.3, 1], gap="large")
    with c1:
        with st.container(key="card_soal"):
            st.markdown(f'<span class="pill lv{soal["level"]}">● Level: {LEVEL_NAMA[soal["level"]]}</span>'
                        f'<span class="pill el">Elemen: {soal["elemen"]}</span>', unsafe_allow_html=True)
            st.markdown(f"<p style='margin-top:.9rem;font-weight:600;color:#1E1B4B'>{ui.e(soal['teks'])}</p>",
                        unsafe_allow_html=True)
            if soal["kode"]:
                baris = "\n".join(f"{i}.  {b}" for i, b in enumerate(soal["kode"].split("\n"), 1))
                st.markdown(f'<div class="code-box">{ui.e(baris)}</div>', unsafe_allow_html=True)
            huruf = "ABCD"
            jawab = st.radio("Pilih jawaban", options=list(range(len(soal["opsi"]))),
                             format_func=lambda i: f"{huruf[i]}.  {soal['opsi'][i]}", index=None,
                             key=f"jwb_{soal['id']}", label_visibility="collapsed")
            st.write("")
            _, bn = st.columns([3, 1.2])
            akhir = no == JUMLAH_SOAL_SESI
            if bn.button("Selesai  ✓" if akhir else "Selanjutnya  →", type="primary", use_container_width=True,
                         disabled=jawab is None):
                benar = jawab == soal["kunci"]
                tes["detail"].append({"id": soal["id"], "level": soal["level"], "jawab": int(jawab), "benar": bool(benar)})
                tes["used"].append(soal["id"])
                tes["level"] = min(3, tes["level"] + 1) if benar else max(1, tes["level"] - 1)
                if akhir:
                    det = tes["detail"]
                    skor = db.skor_dari_detail(det)
                    db.simpan_asesmen(s["id"], kelas["id"], s["nama"], skor, sum(d["benar"] for d in det), len(det),
                                      tes["level"], det)
                    ss.pop("tes")
                    st.cache_data.clear()
                else:
                    tes["cur"] = pilih_soal(tes)
                st.rerun()
    with c2:
        with st.container(key="card_tips2"):
            st.markdown("#### 💡 Tips Mengerjakan")
            st.markdown('<ul class="tips"><li>Baca soal dengan teliti.</li><li>Pilih jawaban yang paling tepat.</li>'
                        '<li>Kesulitan soal akan menyesuaikan jawabanmu.</li>'
                        '<li>Jawaban yang sudah dikirim tidak dapat diubah.</li></ul>', unsafe_allow_html=True)


def siswa_vak(s, kelas, vak):
    ui.page_title("Angket Gaya Belajar", "Pilih seberapa sesuai setiap pernyataan dengan dirimu. Tidak ada jawaban benar atau salah.")
    st.write("")
    if vak:
        st.success(f"Kamu sudah mengisi angket ini. Gaya belajar dominanmu: **{DIM_NAMA[vak['dominan']]}**.")
        if st.button("Lihat Profil Belajar  →", type="primary"):
            ss.page = "Profil Belajar"
            st.rerun()
        return
    urut = ANGKET_VAK[:]
    random.Random(s["id"]).shuffle(urut)
    with st.form("f_vak"):
        jaw = {}
        for i, b in enumerate(urut, 1):
            jaw[b["id"]] = st.select_slider(f"{i}. {b['teks']}", options=list(SKALA_LIKERT), value=3,
                                            format_func=lambda x: SKALA_LIKERT[x], key=f"vak_{b['id']}")
            st.write("")
        ok = st.form_submit_button("Kirim Jawaban", use_container_width=True)
    if ok:
        skor = {d: float(np.mean([jaw[b["id"]] for b in ANGKET_VAK if b["dim"] == d])) for d in "VAK"}
        dom = max(skor, key=skor.get)
        db.simpan_vak(s["id"], kelas["id"], s["nama"], skor["V"], skor["A"], skor["K"], dom, jaw)
        st.cache_data.clear()
        ss.page = "Profil Belajar"
        st.rerun()


def siswa_profil(s, kelas, ases, vak):
    ui.page_title("Profil Belajar", "Ringkasan kemampuan awal dan preferensi belajarmu.")
    st.write("")
    if not (ases and vak):
        st.info("Selesaikan asesmen dan angket gaya belajar terlebih dahulu untuk melihat profilmu.")
        return
    kem = M.kategori_kemampuan(ases["skor"])
    c = st.columns(3)
    with c[0]:
        ui.metric("📊", f"{ases['skor']:.0f}", "Skor kemampuan awal")
    with c[1]:
        ui.metric("🎯", kem, "Kategori kemampuan", "#FEF3C7")
    with c[2]:
        ui.metric("🎧", DIM_NAMA[vak["dominan"]], "Gaya belajar dominan", "#DCFCE7")
    st.write("")
    a, b = st.columns(2, gap="large")
    with a:
        with st.container(key="card_vakbar"):
            st.markdown("#### Preferensi Belajar (VAK)")
            nilai = [vak["v"], vak["a"], vak["k"]]
            fig = go.Figure(go.Bar(x=[(n - 1) / 4 * 100 for n in nilai], y=list(DIM_NAMA.values()), orientation="h",
                                   marker_color=list(ui.WARNA_VAK.values()),
                                   text=[f"{(n - 1) / 4 * 100:.0f}%" for n in nilai], textposition="outside"))
            fig.update_xaxes(range=[0, 110], showgrid=False, visible=False)
            st.plotly_chart(layout_fig(fig, 230), use_container_width=True, config=PLOT_CFG)
    with b:
        with st.container(key="card_arti"):
            st.markdown("#### Apa artinya?")
            g = M.REKOMENDASI_GAYA[vak["dominan"]]
            st.markdown(f"Kamu cenderung belajar paling baik melalui **{g['strategi'].lower()}**. "
                        f"Media yang cocok untukmu: {g['media']}")
            st.markdown(f"Kemampuan awalmu di Informatika termasuk kategori **{kem}**.")


def siswa_rekomendasi(ases, vak, kep):
    ui.page_title("Rekomendasi Belajar", "Saran cara belajar yang sesuai dengan profilmu.")
    st.write("")
    if not (ases and vak):
        st.info("Selesaikan asesmen dan angket gaya belajar terlebih dahulu.")
        return
    r = M.rekomendasi(M.kategori_kemampuan(ases["skor"]), vak["dominan"])
    if kep:
        st.markdown(f'<div class="info-box">📌 Strategi dari gurumu: <b>{ui.e(kep["strategi"])}</b>'
                    f'{"<br>" + ui.e(kep["catatan"]) if kep["catatan"] else ""}</div>', unsafe_allow_html=True)
        st.write("")
    c = st.columns(3, gap="medium")
    for col, (ic, judul, isi) in zip(c, [("📚", "Cara belajar", r["aktivitas"]), ("🖼️", "Media yang cocok", r["media"]),
                                         ("🚀", "Fokus belajar", r["konten"])]):
        col.markdown(f'<div class="card"><div style="font-size:30px">{ic}</div><h4>{judul}</h4>'
                     f'<p style="color:#334155;font-size:.92rem">{ui.e(isi)}</p></div>', unsafe_allow_html=True)


# =====================================================================
# PORTAL GURU
# =====================================================================
GURU_MENU = [("🏠", "Dashboard"), ("🔑", "Kelas & Kode"), ("👥", "Data Siswa"), ("📝", "Bank Soal & Angket"),
             ("📈", "Analisis Instrumen"), ("🧬", "Pengelompokan GMM"), ("✅", "Validasi Profil"),
             ("🗳️", "Klasifikasi & Voting"), ("⚖️", "Keputusan Guru"), ("💡", "Profil & Rekomendasi"),
             ("📋", "Evaluasi & Angket")]
SEKSI_GURU = {"Pengelompokan GMM": "Intelligent Hybrid", "Keputusan Guru": "Keputusan"}


def portal_guru():
    g = ss.guru
    ui.sidebar_brand("Teacher Portal", "#10B981")
    kelas = db.kelas_guru(g["id"])
    if kelas:
        ids = [k["id"] for k in kelas]
        ss.setdefault("kelas_id", ids[0])
        if ss.kelas_id not in ids:
            ss.kelas_id = ids[0]
        ss.kelas_id = st.sidebar.selectbox("Kelas", ids, index=ids.index(ss.kelas_id),
                                           format_func=lambda i: next(f"{k['nama']} · {k['periode']}" for k in kelas if k["id"] == i))
    sidebar_nav(GURU_MENU, "g", SEKSI_GURU)
    ui.sidebar_user(g["nama"], "Guru Informatika")
    if st.sidebar.button("↩  Keluar", key="g_out"):
        ss.pop("guru", None)
        go_to("landing")

    page = ss.page or "Dashboard"
    if not kelas and page != "Kelas & Kode" and page != "Evaluasi & Angket":
        ui.page_title(page)
        st.info("Belum ada kelas. Buat kelas terlebih dahulu di menu **Kelas & Kode**.")
        return
    k = next((x for x in kelas if x["id"] == ss.get("kelas_id")), None)
    {
        "Dashboard": guru_dashboard, "Kelas & Kode": guru_kelas, "Data Siswa": guru_data,
        "Bank Soal & Angket": guru_bank, "Analisis Instrumen": guru_instrumen,
        "Pengelompokan GMM": guru_gmm, "Validasi Profil": guru_validasi, "Klasifikasi & Voting": guru_klasifikasi,
        "Keputusan Guru": guru_keputusan, "Profil & Rekomendasi": guru_profil, "Evaluasi & Angket": guru_evaluasi,
    }[page](g, k, kelas)


def butuh_data(res, olah):
    if res is None:
        st.warning(f"Analisis membutuhkan minimal {M.MIN_DATA} siswa yang telah menyelesaikan asesmen dan angket "
                   f"(saat ini {len(olah)} siswa).")
        return True
    return False


def guru_dashboard(g, k, kelas):
    ui.page_title("Dashboard Guru", "Ringkasan pelaksanaan asesmen dan hasil analisis pembelajaran.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    n, selesai = len(df), len(olah)
    akurasi = f"{res['klas']['tabel'].iloc[0]['Akurasi'] * 100:.2f}%" if res else "–"
    nk = res["gmm"]["k"] if res else "–"
    c = st.columns(4)
    with c[0]:
        ui.metric("👥", n, "Total siswa")
    with c[1]:
        ui.metric("✅", selesai, f"Selesai asesmen ({selesai / n * 100:.1f}%)" if n else "Selesai asesmen", "#DCFCE7")
    with c[2]:
        ui.metric("📊", akurasi, f"Akurasi model ({res['klas']['terbaik']})" if res else "Akurasi model", "#DBEAFE")
    with c[3]:
        ui.metric("⭐", nk, "Jumlah klaster (GMM)", "#FEF3C7")
    st.write("")
    if selesai == 0:
        st.info(f"Belum ada siswa yang menyelesaikan asesmen. Bagikan kode kelas **{k['kode']}** kepada siswa.")
        return
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_dvak"):
            st.markdown("#### Distribusi Preferensi Belajar (VAK)")
            cnt = olah["dominan"].map(DIM_NAMA).value_counts().reindex(DIM_NAMA.values(), fill_value=0)
            fig = go.Figure(go.Pie(labels=cnt.index, values=cnt.values, hole=.62, sort=False,
                                   marker=dict(colors=list(ui.WARNA_VAK.values())), textinfo="percent"))
            fig.add_annotation(text=f"<b style='font-size:26px'>{selesai}</b><br>Siswa", showarrow=False)
            st.plotly_chart(layout_fig(fig, 290), use_container_width=True, config=PLOT_CFG)
    with b:
        with st.container(key="card_dkem"):
            st.markdown("#### Distribusi Kemampuan Awal")
            kem = olah["skor"].apply(M.kategori_kemampuan).value_counts().reindex(["Rendah", "Sedang", "Tinggi"], fill_value=0)
            fig = go.Figure(go.Bar(x=kem.index, y=kem.values, text=kem.values, textposition="outside",
                                   marker_color=list(ui.WARNA_KEMAMPUAN.values()), width=.55))
            fig.update_yaxes(gridcolor="#EEF0F8", range=[0, max(kem.values) * 1.2 + 1])
            st.plotly_chart(layout_fig(fig, 290), use_container_width=True, config=PLOT_CFG)
    a, b = st.columns([1.6, 1], gap="medium")
    with a:
        with st.container(key="card_akt"):
            st.markdown("#### Aktivitas Terbaru")
            akt = pd.DataFrame(db.aktivitas(k["id"]))
            if len(akt):
                akt.columns = ["Waktu", "Aktivitas", "Keterangan"]
                st.dataframe(akt, hide_index=True, use_container_width=True)
    with b:
        with st.container(key="card_akses"):
            st.markdown("#### Akses Cepat")
            x, y = st.columns(2)
            for col, (lbl, tujuan) in zip([x, y, x, y], [("🔑 Kode Kelas", "Kelas & Kode"), ("🧬 Analisis AI", "Pengelompokan GMM"),
                                                         ("💡 Rekomendasi", "Profil & Rekomendasi"), ("⚖️ Keputusan", "Keputusan Guru")]):
                if col.button(lbl, use_container_width=True, key=f"ak_{tujuan}"):
                    ss.page = tujuan
                    st.rerun()
            st.download_button("⬇ Unduh Laporan (CSV)", laporan_csv(df, res), f"laporan_{k['nama']}.csv",
                               "text/csv", use_container_width=True)


def laporan_csv(df, res):
    out = df[["absen", "nama", "skor", "benar", "jumlah", "v", "a", "k", "dominan", "keputusan", "catatan"]].copy()
    out["kategori_kemampuan"] = out["skor"].apply(M.kategori_kemampuan)
    out["gaya_dominan"] = out["dominan"].map(DIM_NAMA)
    if res is not None:
        kl = res["gmm"]["data"].set_index("siswa_id")["klaster"]
        out["klaster"] = df["siswa_id"].map(kl)
        out["rekomendasi_sistem"] = [M.strategi_otomatis(km, gd) if gd in ("V", "A", "K") else ""
                                     for km, gd in zip(out["kategori_kemampuan"], out["dominan"])]
    out = out.drop(columns=["dominan"])
    return out.to_csv(index=False).encode("utf-8-sig")


def guru_kelas(g, k, kelas):
    ui.page_title("Kelas & Kode Kelas", "Bagikan tautan aplikasi dan kode kelas kepada siswa agar mereka dapat masuk.")
    st.write("")
    if k:
        a, b = st.columns([1.2, 1], gap="large")
        with a:
            with st.container(key="card_kode"):
                st.markdown(f"#### {ui.e(k['nama'])} · {ui.e(k['mapel'])}")
                st.caption(f"Periode {k['periode']} · {k['n_siswa']} siswa terdaftar")
                st.markdown(f'<div class="kode-kelas">{ui.e(k["kode"])}</div>', unsafe_allow_html=True)
                st.write("")
                st.code(k["kode"], language=None)
                x, y = st.columns(2)
                if x.button("🔄 Buat kode baru", use_container_width=True):
                    db.ganti_kode(k["id"], k["nama"])
                    st.rerun()
                with y.popover("🗑 Hapus kelas", use_container_width=True):
                    st.write("Semua data siswa di kelas ini akan dihapus permanen.")
                    if st.button("Ya, hapus", type="primary"):
                        db.hapus_kelas(k["id"])
                        ss.pop("kelas_id", None)
                        st.cache_data.clear()
                        st.rerun()
        with b:
            with st.container(key="card_cara"):
                st.markdown("#### Cara siswa masuk")
                for i, t in enumerate(["Buka tautan aplikasi yang dibagikan guru.",
                                       "Pilih <b>Mulai Asesmen</b> pada halaman depan.",
                                       f"Isi <b>kode kelas</b> <code>{ui.e(k['kode'])}</code>, nama lengkap, dan nomor absen.",
                                       "Kerjakan asesmen kemampuan awal, lalu angket gaya belajar.",
                                       "Hasil otomatis masuk ke dashboard guru."], 1):
                    st.markdown(f'<div class="step"><div class="no" style="background:#4F46E5">{i}</div><div>{t}</div></div>',
                                unsafe_allow_html=True)
    st.write("")
    with st.container(key="card_baru"):
        st.markdown("#### Buat kelas baru")
        with st.form("f_kelas", clear_on_submit=True):
            x, y, z = st.columns(3)
            nama = x.text_input("Nama kelas", placeholder="Kelas 8B")
            mapel = y.text_input("Mata pelajaran", value="Informatika")
            periode = z.text_input("Periode", value="Ganjil 2026")
            ok = st.form_submit_button("Buat kelas")
        if ok and nama:
            kid, kode = db.buat_kelas(g["id"], nama, mapel, periode)
            ss.kelas_id = kid
            st.success(f"Kelas dibuat. Kode kelas: **{kode}**")
            st.rerun()
    if kelas:
        st.write("")
        st.dataframe(pd.DataFrame(kelas)[["nama", "mapel", "periode", "kode", "n_siswa"]]
                     .rename(columns={"nama": "Kelas", "mapel": "Mapel", "periode": "Periode", "kode": "Kode", "n_siswa": "Jumlah siswa"}),
                     hide_index=True, use_container_width=True)


def guru_data(g, k, kelas):
    ui.page_title("Data Siswa", f"{k['nama']} · {k['mapel']}")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    tampil = df[["absen", "nama", "skor", "benar", "v", "a", "k", "dominan", "keputusan"]].copy()
    tampil["kemampuan"] = tampil["skor"].apply(M.kategori_kemampuan)
    tampil["dominan"] = tampil["dominan"].map(DIM_NAMA)
    tampil["status"] = np.where(df["skor"].notna() & df["v"].notna(), "Lengkap",
                                np.where(df["skor"].notna(), "Belum angket", "Belum asesmen"))
    if res is not None:
        tampil["klaster"] = df["siswa_id"].map(res["gmm"]["data"].set_index("siswa_id")["klaster"])
    cari = st.text_input("Cari nama siswa", placeholder="Ketik nama…")
    tampil["keputusan"] = tampil["keputusan"].fillna("–")
    tampil["dominan"] = tampil["dominan"].fillna("–")
    if cari:
        tampil = tampil[tampil["nama"].str.contains(cari, case=False)]
    st.dataframe(tampil, hide_index=True, use_container_width=True, height=520,
                 column_config={"absen": "No", "nama": "Nama", "skor": st.column_config.ProgressColumn("Skor", min_value=0, max_value=100, format="%.0f"),
                                "benar": "Benar", "v": st.column_config.NumberColumn("V", format="%.2f"),
                                "a": st.column_config.NumberColumn("A", format="%.2f"),
                                "k": st.column_config.NumberColumn("K", format="%.2f"),
                                "dominan": "Gaya dominan", "keputusan": "Keputusan guru", "kemampuan": "Kemampuan",
                                "status": "Status", "klaster": "Klaster"})
    st.download_button("⬇ Unduh data (CSV)", laporan_csv(df, res), f"data_siswa_{k['nama']}.csv", "text/csv")


def guru_bank(g, k, kelas):
    ui.page_title("Bank Soal & Angket", "Instrumen yang digunakan sistem: tes diagnostik kemampuan awal dan angket preferensi belajar VAK.")
    st.write("")
    t1, t2 = st.tabs([f"Tes diagnostik ({len(SOAL)} butir)", f"Angket VAK ({len(ANGKET_VAK)} butir)"])
    with t1:
        st.markdown(f'<div class="info-box">Setiap siswa mengerjakan <b>{JUMLAH_SOAL_SESI} soal</b>. Soal pertama tingkat '
                    f'<b>{LEVEL_NAMA[LEVEL_AWAL]}</b>; jawaban benar menaikkan tingkat kesulitan, jawaban salah menurunkannya. '
                    f'Skor kemampuan = 50% ketepatan jawaban + 50% rerata tingkat kesulitan soal yang dihadapi (skala 0–100).</div>', unsafe_allow_html=True)
        st.write("")
        for lv in (1, 2, 3):
            st.markdown(f"##### Level {LEVEL_NAMA[lv]}")
            for s in [x for x in SOAL if x["level"] == lv]:
                with st.expander(f"{s['id']} · {s['elemen']} — {s['teks'][:80]}"):
                    st.write(s["teks"])
                    if s["kode"]:
                        st.code(s["kode"], language=None)
                    for i, o in enumerate(s["opsi"]):
                        st.markdown(("✅ " if i == s["kunci"] else "▫️ ") + f"{'ABCD'[i]}. {o}")
    with t2:
        st.markdown('<div class="info-box">Skala Likert 1–5. Skor tiap dimensi = rata-rata butir dimensi tersebut; '
                    'gaya dominan = dimensi dengan skor tertinggi.</div>', unsafe_allow_html=True)
        st.write("")
        st.dataframe(pd.DataFrame([{"Kode": b["id"], "Dimensi": DIM_NAMA[b["dim"]], "Pernyataan": b["teks"]} for b in ANGKET_VAK]),
                     hide_index=True, use_container_width=True)


def guru_instrumen(g, k, kelas):
    ui.page_title("Analisis Instrumen", "Karakteristik butir tes diagnostik dan reliabilitas angket VAK berdasarkan respons siswa.")
    st.write("")
    df = db.data_kelas(k["id"])
    det = [d for x in df["detail_asesmen"].dropna() for d in json.loads(x)]
    a, b = st.columns([1.3, 1], gap="medium")
    with a:
        with st.container(key="card_butir"):
            st.markdown("#### Tingkat kesukaran butir (p)")
            if det:
                d = pd.DataFrame(det).groupby("id").agg(Dikerjakan=("benar", "size"), Benar=("benar", "sum")).reset_index()
                d["p"] = d["Benar"] / d["Dikerjakan"]
                d["Level"] = d["id"].map(lambda i: LEVEL_NAMA[SOAL_BY_ID[i]["level"]])
                d["Kategori p"] = pd.cut(d["p"], [-0.01, 0.3, 0.7, 1.0], labels=["Sukar", "Sedang", "Mudah"])
                st.dataframe(d.rename(columns={"id": "Butir"}), hide_index=True, use_container_width=True, height=420,
                             column_config={"p": st.column_config.NumberColumn(format="%.2f")})
                st.caption("Pada tes adaptif, butir level sulit cenderung dikerjakan siswa berkemampuan lebih tinggi; "
                           "nilai p dibaca bersama level butir.")
            else:
                st.info("Belum ada data asesmen.")
    with b:
        with st.container(key="card_alpha"):
            st.markdown("#### Reliabilitas angket VAK")
            jaw = pd.DataFrame([json.loads(x) for x in df["detail_vak"].dropna()])
            if len(jaw) >= 3:
                rows = []
                for dmn in "VAK":
                    kol = [x["id"] for x in ANGKET_VAK if x["dim"] == dmn]
                    al = M.cronbach_alpha(jaw[kol].values)
                    rows.append({"Dimensi": DIM_NAMA[dmn], "Butir": len(kol), "Cronbach's α": al, "Kategori": M.kategori_alpha(al)})
                al_all = M.cronbach_alpha(jaw[[x["id"] for x in ANGKET_VAK]].values)
                rows.append({"Dimensi": "Keseluruhan", "Butir": len(ANGKET_VAK), "Cronbach's α": al_all, "Kategori": M.kategori_alpha(al_all)})
                st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True,
                             column_config={"Cronbach's α": st.column_config.NumberColumn(format="%.3f")})
                st.caption(f"Responden: {len(jaw)} siswa. Kriteria: α ≥ 0,70 reliabel.")
            else:
                st.info("Belum cukup data angket.")


def guru_gmm(g, k, kelas):
    ui.page_title("Pengelompokan GMM", "Penemuan pola karakteristik siswa dengan Gaussian Mixture Model.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    if butuh_data(res, olah):
        return
    gm, interp = res["gmm"], res["interp"]
    a, b = st.columns([1.6, 1], gap="medium")
    with a:
        with st.container(key="card_scatter"):
            st.markdown("#### Visualisasi Klaster GMM")
            d = gm["data"].copy()
            d["Klaster"] = "Klaster " + d["klaster"].astype(str)
            fig = px.scatter(d, x="pc1", y="pc2", color="Klaster", hover_data={"nama": True, "skor": ":.0f", "pc1": False, "pc2": False},
                             color_discrete_sequence=ui.WARNA_KLASTER,
                             category_orders={"Klaster": sorted(d["Klaster"].unique())})
            fig.update_traces(marker=dict(size=9, opacity=.85, line=dict(width=1, color="#fff")))
            v = gm["varian_pca"]
            fig.update_xaxes(title=f"Komponen 1 ({v[0] * 100:.0f}%)", gridcolor="#EEF0F8", zeroline=False)
            fig.update_yaxes(title=f"Komponen 2 ({v[1] * 100:.0f}%)", gridcolor="#EEF0F8", zeroline=False)
            st.plotly_chart(layout_fig(fig, 380), use_container_width=True, config=PLOT_CFG)
    with b:
        with st.container(key="card_ringkas"):
            st.markdown("#### Ringkasan GMM")
            st.dataframe(pd.DataFrame({"Parameter": ["Jumlah klaster (K)", "Tipe kovarians", "Metode optimasi",
                                                     "Kriteria pemilihan", "Nilai BIC", "Silhouette score", "Fitur"],
                                       "Nilai": [str(gm["k"]), gm["kovarians"], "EM", "BIC terkecil",
                                                 f"{gm['bic']:.2f}", f"{gm['silhouette']:.3f}", "Skor, V, A, K"]}),
                         hide_index=True, use_container_width=True)
        with st.container(key="card_distk"):
            st.markdown("#### Distribusi Klaster")
            cnt = gm["data"]["klaster"].value_counts().sort_index()
            fig = go.Figure(go.Pie(labels=[f"Klaster {i}" for i in cnt.index], values=cnt.values, hole=.6, sort=False,
                                   marker=dict(colors=ui.WARNA_KLASTER), textinfo="percent"))
            fig.add_annotation(text=f"<b style='font-size:22px'>{cnt.sum()}</b><br>Siswa", showarrow=False)
            st.plotly_chart(layout_fig(fig, 240), use_container_width=True, config=PLOT_CFG)
    a, b = st.columns([1, 1.4], gap="medium")
    with a:
        with st.container(key="card_bic"):
            st.markdown("#### Pemilihan jumlah klaster")
            sel = gm["seleksi"]
            fig = px.line(sel, x="K", y="BIC", color="Kovarians", markers=True,
                          color_discrete_sequence=[ui.PRIMARY, "#22C55E", "#F59E0B", "#EC4899"])
            terpilih = sel.loc[sel["BIC"].idxmin()]
            fig.add_trace(go.Scatter(x=[terpilih["K"]], y=[terpilih["BIC"]], mode="markers", name="Terpilih",
                                     marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(width=3, color="#1E1B4B"))))
            fig.update_xaxes(title="Jumlah klaster (K)", dtick=1, gridcolor="#EEF0F8")
            fig.update_yaxes(gridcolor="#EEF0F8")
            st.plotly_chart(layout_fig(fig, 260), use_container_width=True, config=PLOT_CFG)
    with b:
        with st.container(key="card_interp"):
            st.markdown("#### Interpretasi klaster")
            st.dataframe(interp.drop(columns=["kode_gaya"]), hide_index=True, use_container_width=True,
                         column_config={"V": st.column_config.NumberColumn(format="%.2f"), "A": st.column_config.NumberColumn(format="%.2f"),
                                        "K": st.column_config.NumberColumn(format="%.2f")})
    teks = "; ".join(f"Klaster {r['Klaster']}: {r['Label Profil'].lower()} ({r['Jumlah']} siswa)" for _, r in interp.iterrows())
    st.markdown(f'<div class="info-box">ℹ️ <b>Interpretasi:</b> Sistem mengelompokkan siswa ke dalam {gm["k"]} klaster '
                f'berdasarkan kemampuan awal dan preferensi belajar (VAK). {ui.e(teks)}.</div>', unsafe_allow_html=True)


def guru_validasi(g, k, kelas):
    ui.page_title("Validasi Profil", "Kesesuaian klaster GMM dengan kriteria teoretis kemampuan awal dan gaya belajar.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    if butuh_data(res, olah):
        return
    tab_kem, tab_gaya, kemurnian = M.validasi_profil(res["gmm"]["data"])
    c = st.columns(3)
    with c[0]:
        ui.metric("🎯", f"{kemurnian * 100:.1f}%", "Kemurnian klaster (kemampuan)")
    with c[1]:
        ui.metric("📐", f"{res['gmm']['silhouette']:.3f}", "Silhouette score", "#DCFCE7")
    with c[2]:
        ui.metric("📊", f"{res['gmm']['data']['prob_klaster'].mean() * 100:.1f}%", "Rerata probabilitas keanggotaan", "#FEF3C7")
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(key="card_vk"):
            st.markdown("#### Klaster × Kategori kemampuan")
            fig = px.imshow(tab_kem.values, x=tab_kem.columns, y=[f"Klaster {i}" for i in tab_kem.index], text_auto=True,
                            color_continuous_scale=["#EEF2FF", ui.PRIMARY], aspect="auto")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(layout_fig(fig, 280), use_container_width=True, config=PLOT_CFG)
    with b:
        with st.container(key="card_vg"):
            st.markdown("#### Klaster × Gaya belajar dominan")
            fig = px.imshow(tab_gaya.values, x=tab_gaya.columns, y=[f"Klaster {i}" for i in tab_gaya.index], text_auto=True,
                            color_continuous_scale=["#FFF7ED", "#F59E0B"], aspect="auto")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(layout_fig(fig, 280), use_container_width=True, config=PLOT_CFG)
    st.markdown(f'<div class="info-box"><b>Kriteria profil.</b> Kemampuan awal: Rendah (&lt; {M.BATAS_KEMAMPUAN[0]}), '
                f'Sedang ({M.BATAS_KEMAMPUAN[0]}–{M.BATAS_KEMAMPUAN[1] - 0.1:.1f}), Tinggi (≥ {M.BATAS_KEMAMPUAN[1]}). '
                f'Gaya belajar dominan: dimensi VAK dengan rerata skor tertinggi. Label klaster ditentukan dari rerata skor '
                f'dan gaya dominan anggota klaster.</div>', unsafe_allow_html=True)


def guru_klasifikasi(g, k, kelas):
    ui.page_title("Klasifikasi & Voting", "Perbandingan Decision Tree, Random Forest, Gradient Boosting, dan Voting Ensemble.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    if butuh_data(res, olah):
        return
    kl = res["klas"]
    tb = kl["tabel"].copy()
    best = tb.iloc[0]
    c = st.columns(4)
    for col, (m, ic) in zip(c, [("Akurasi", "🎯"), ("Presisi", "📐"), ("Recall", "🔁"), ("F1-score", "⚖️")]):
        with col:
            ui.metric(ic, f"{best[m] * 100:.2f}%", f"{m} · {best['Model']}")
    st.write("")
    a, b = st.columns([1.4, 1], gap="medium")
    with a:
        with st.container(key="card_banding"):
            st.markdown("#### Perbandingan model")
            long = tb.melt(id_vars="Model", var_name="Metrik", value_name="Nilai")
            fig = px.bar(long, x="Metrik", y="Nilai", color="Model", barmode="group",
                         color_discrete_sequence=["#4F46E5", "#22C55E", "#F59E0B", "#EC4899"])
            fig.update_yaxes(range=[max(0, long["Nilai"].min() - .1), 1.0], tickformat=".0%", gridcolor="#EEF0F8")
            st.plotly_chart(layout_fig(fig, 320), use_container_width=True, config=PLOT_CFG)
            st.dataframe(tb, hide_index=True, use_container_width=True,
                         column_config={m: st.column_config.NumberColumn(format="%.4f") for m in ["Akurasi", "Presisi", "Recall", "F1-score"]})
            st.caption(f"Validasi silang {kl['n_fold']}-fold bertingkat (stratified). Label target = klaster hasil GMM. "
                       f"Model dengan akurasi tertinggi digunakan sistem untuk memprofilkan siswa baru.")
    with b:
        with st.container(key="card_cm"):
            st.markdown(f"#### Confusion matrix · {kl['terbaik']}")
            labs = [f"K{i}" for i in kl["labels"]]
            fig = px.imshow(kl["cm"], x=labs, y=labs, text_auto=True, color_continuous_scale=["#EEF2FF", ui.PRIMARY])
            fig.update_coloraxes(showscale=False)
            fig.update_xaxes(title="Prediksi")
            fig.update_yaxes(title="Aktual")
            st.plotly_chart(layout_fig(fig, 270), use_container_width=True, config=PLOT_CFG)
        with st.container(key="card_imp"):
            st.markdown("#### Kepentingan fitur")
            p = kl["penting"]
            fig = go.Figure(go.Bar(x=p["Kepentingan"], y=p["Fitur"], orientation="h", marker_color=ui.PRIMARY))
            fig.update_xaxes(gridcolor="#EEF0F8")
            st.plotly_chart(layout_fig(fig, 200), use_container_width=True, config=PLOT_CFG)


def guru_keputusan(g, k, kelas):
    ui.page_title("Keputusan Guru", "Sistem memberi rekomendasi; guru menetapkan strategi akhir untuk setiap siswa.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    if len(olah) == 0:
        st.info("Belum ada siswa yang menyelesaikan asesmen dan angket.")
        return
    d = df.dropna(subset=["skor", "v"]).copy()
    d["Kemampuan"] = d["skor"].apply(M.kategori_kemampuan)
    d["Gaya"] = d["dominan"].map(DIM_NAMA)
    d["Rekomendasi sistem"] = [M.strategi_otomatis(a, b) for a, b in zip(d["Kemampuan"], d["dominan"])]
    if res is not None:
        d["Klaster"] = d["siswa_id"].map(res["gmm"]["data"].set_index("siswa_id")["klaster"])
    d["Keputusan guru"] = d["keputusan"].fillna(d["Rekomendasi sistem"])
    d["Catatan"] = d["catatan"].fillna("")
    filt = st.segmented_control("Tampilkan", ["Semua", "Belum diputuskan", "Sudah diputuskan"], default="Semua")
    if filt == "Belum diputuskan":
        d = d[d["keputusan"].isna()]
    elif filt == "Sudah diputuskan":
        d = d[d["keputusan"].notna()]
    kol = ["siswa_id", "absen", "nama", "skor", "Kemampuan", "Gaya"] + (["Klaster"] if "Klaster" in d else []) + \
          ["Rekomendasi sistem", "Keputusan guru", "Catatan"]
    ed = st.data_editor(d[kol], hide_index=True, use_container_width=True, height=480,
                        disabled=[c for c in kol if c not in ("Keputusan guru", "Catatan")],
                        column_config={"siswa_id": None, "absen": "No", "nama": "Nama",
                                       "skor": st.column_config.NumberColumn("Skor", format="%.0f"),
                                       "Keputusan guru": st.column_config.SelectboxColumn(options=M.STRATEGI_PILIHAN, required=True, width="medium"),
                                       "Catatan": st.column_config.TextColumn(width="medium")}, key="ed_kep")
    x, y = st.columns([1, 3])
    if x.button("💾 Simpan keputusan", type="primary", use_container_width=True):
        for _, r in ed.iterrows():
            db.simpan_keputusan(int(r["siswa_id"]), k["id"], r["Keputusan guru"], r["Catatan"], r["nama"])
        st.cache_data.clear()
        st.success(f"{len(ed)} keputusan tersimpan.")
    sudah = d[d["keputusan"].notna()]
    if len(sudah):
        sesuai = (sudah["keputusan"] == sudah["Rekomendasi sistem"]).mean() * 100
        info = f"Keputusan tersimpan: <b>{len(sudah)}</b> siswa · sesuai rekomendasi sistem: <b>{sesuai:.1f}%</b>"
    else:
        info = "Belum ada keputusan tersimpan."
    y.markdown(f'<div style="padding-top:.5rem;color:#475569;font-size:.9rem">{info}</div>', unsafe_allow_html=True)


def guru_profil(g, k, kelas):
    ui.page_title("Profil & Rekomendasi", "Profil diagnostik per siswa dan rekomendasi pembelajaran berdiferensiasi.")
    st.write("")
    df, olah, res = analisis_kelas(k["id"])
    if len(olah) == 0:
        st.info("Belum ada siswa yang menyelesaikan asesmen dan angket.")
        return
    t1, t2 = st.tabs(["Per siswa", "Per kelompok (klaster)"])
    with t1:
        pilih = st.selectbox("Pilih siswa", olah["siswa_id"].tolist(),
                             format_func=lambda i: f"{int(olah.set_index('siswa_id').loc[i, 'absen'])}. {olah.set_index('siswa_id').loc[i, 'nama']}")
        r = olah.set_index("siswa_id").loc[pilih]
        kem = M.kategori_kemampuan(r["skor"])
        rek = M.rekomendasi(kem, r["dominan"])
        kl = int(res["gmm"]["data"].set_index("siswa_id").loc[pilih, "klaster"]) if res is not None else None
        c = st.columns(4)
        with c[0]:
            ui.metric("📊", f"{r['skor']:.0f}", "Skor kemampuan awal")
        with c[1]:
            ui.metric("🎯", kem, "Kategori kemampuan", "#FEF3C7")
        with c[2]:
            ui.metric("🎧", DIM_NAMA[r["dominan"]], "Gaya dominan", "#DCFCE7")
        with c[3]:
            ui.metric("🧬", f"Klaster {kl}" if kl else "–", "Kelompok GMM", "#DBEAFE")
        st.write("")
        a, b = st.columns([1, 1.5], gap="medium")
        with a:
            with st.container(key="card_radar"):
                st.markdown("#### Profil VAK")
                vals = [(r["v"] - 1) / 4 * 100, (r["a"] - 1) / 4 * 100, (r["k"] - 1) / 4 * 100]
                fig = go.Figure(go.Scatterpolar(r=vals + vals[:1], theta=list(DIM_NAMA.values()) + ["Visual"], fill="toself",
                                                line_color=ui.PRIMARY, fillcolor="rgba(79,70,229,.25)"))
                fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], showticklabels=False), bgcolor="rgba(0,0,0,0)"))
                fig = layout_fig(fig, 280)
                fig.update_layout(margin=dict(l=50, r=50, t=20, b=20))
                st.plotly_chart(fig, use_container_width=True, config=PLOT_CFG)
        with b:
            with st.container(key="card_rek"):
                st.markdown(f"#### Rekomendasi: {rek['ringkas']}")
                st.markdown(f"**Diferensiasi konten.** {rek['konten']}\n\n**Diferensiasi proses.** {rek['proses']}\n\n"
                            f"**Diferensiasi produk.** {rek['produk']}\n\n**Media.** {rek['media']}\n\n"
                            f"**Aktivitas.** {rek['aktivitas']}")
    with t2:
        if res is None:
            butuh_data(res, olah)
        else:
            for _, ri in res["interp"].iterrows():
                rk = M.rekomendasi(ri["Kemampuan"], ri["kode_gaya"])
                warna = ui.WARNA_KLASTER[(ri["Klaster"] - 1) % len(ui.WARNA_KLASTER)]
                st.markdown(f'<div class="card" style="border-left:6px solid {warna};margin-bottom:.8rem">'
                            f'<h4>Klaster {ri["Klaster"]} · {ui.e(ri["Label Profil"])} · {ri["Jumlah"]} siswa</h4>'
                            f'<p style="font-size:.9rem;color:#334155;margin:0"><b>Strategi:</b> {ui.e(rk["ringkas"])}<br>'
                            f'<b>Konten:</b> {ui.e(rk["konten"])}<br><b>Proses:</b> {ui.e(rk["proses"])}<br>'
                            f'<b>Produk:</b> {ui.e(rk["produk"])}<br><b>Media:</b> {ui.e(rk["media"])}</p></div>',
                            unsafe_allow_html=True)


def guru_evaluasi(g, k, kelas):
    ui.page_title("Evaluasi & Angket", "Angket kepraktisan sistem untuk guru.")
    st.write("")
    a, b = st.columns([1.4, 1], gap="large")
    with a:
        with st.container(key="card_eval"):
            st.markdown("#### Angket kepraktisan")
            with st.form("f_eval"):
                skor = {}
                for i, t in enumerate(ANGKET_KEPRAKTISAN, 1):
                    skor[i] = st.select_slider(f"{i}. {t}", options=list(SKALA_LIKERT), value=4,
                                               format_func=lambda x: SKALA_LIKERT[x], key=f"ev{i}")
                saran = st.text_area("Saran perbaikan")
                ok = st.form_submit_button("Kirim")
            if ok:
                db.simpan_evaluasi(g["id"], skor, saran)
                st.success("Terima kasih, penilaian tersimpan.")
    with b:
        with st.container(key="card_hasil_eval"):
            st.markdown("#### Rekapitulasi")
            ev = db.evaluasi_semua()
            if not ev:
                st.info("Belum ada penilaian.")
            else:
                mat = np.array([[json.loads(e["skor"])[str(i)] for i in range(1, len(ANGKET_KEPRAKTISAN) + 1)] for e in ev])
                persen = mat.sum() / (mat.size * 5) * 100
                ui.metric("📋", f"{persen:.1f}%", f"{M.kategori_persen(persen)} · {len(ev)} responden")
                st.write("")
                per = pd.DataFrame({"Butir": range(1, len(ANGKET_KEPRAKTISAN) + 1), "Rerata": mat.mean(axis=0)})
                st.dataframe(per, hide_index=True, use_container_width=True,
                             column_config={"Rerata": st.column_config.ProgressColumn(min_value=1, max_value=5, format="%.2f")})


# =====================================================================
# ROUTER
# =====================================================================
if ss.view == "landing":
    landing()
elif ss.view == "login_siswa":
    login_siswa()
elif ss.view == "login_guru":
    login_guru()
elif ss.view == "siswa" and "siswa" in ss:
    portal_siswa()
elif ss.view == "guru" and "guru" in ss:
    portal_guru()
else:
    go_to("landing")
