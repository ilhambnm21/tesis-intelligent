"""Gaya tampilan dan komponen antarmuka."""
import html

import streamlit as st

PRIMARY = "#4F46E5"
PRIMARY_DARK = "#3730A3"
NAVY = "#1E1B4B"
WARNA_VAK = {"Visual": "#3B82F6", "Auditori": "#8B5CF6", "Kinestetik": "#F59E0B"}
WARNA_KEMAMPUAN = {"Rendah": "#F87171", "Sedang": "#3B82F6", "Tinggi": "#22C55E"}
WARNA_KLASTER = ["#3B82F6", "#F59E0B", "#22C55E", "#EC4899", "#8B5CF6", "#14B8A6"]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, .stButton button, input, textarea, select {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}}
/* Perbesar seluruh tampilan ~12,5% (semua ukuran berbasis rem ikut membesar) */
html {{ font-size: 112.5%; }}
.stApp {{ background: #F5F6FB; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{ visibility: hidden; height: 0; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }}
h1, h2, h3, h4 {{ color: {NAVY}; font-weight: 800 !important; letter-spacing: -0.01em; }}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NAVY} 0%, #231F5C 100%); }}
[data-testid="stSidebar"] * {{ color: #E0E7FF; }}
[data-testid="stSidebar"] .stButton button {{
    width: 100%; justify-content: flex-start; text-align: left; border: none; border-radius: 12px;
    background: transparent; color: #C7D2FE; font-weight: 500; padding: 0.55rem 0.9rem; box-shadow: none;
}}
[data-testid="stSidebar"] .stButton button:hover {{ background: rgba(255,255,255,0.08); color: #fff; }}
[data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {{
    background: linear-gradient(90deg, {PRIMARY} 0%, #6366F1 100%); color: #fff; font-weight: 700;
}}
[data-testid="stSidebar"] .stButton button p {{ font-size: 0.92rem; }}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: #fff; border-radius: 12px; }}
[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: {NAVY} !important; }}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.2rem; }}
[data-testid="stSidebar"] .stButton button > div,
[data-testid="stSidebar"] .stButton button > div > span {{ justify-content: flex-start !important; width: 100%; display: flex; }}
[data-testid="stSidebar"] .stButton button p {{ text-align: left; width: 100%; }}
[data-testid="stSidebar"] [data-testid="stSelectbox"] input {{ color: {NAVY} !important; -webkit-text-fill-color: {NAVY}; font-weight: 600; }}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] {{ background: #fff; border-radius: 12px; }}
[data-testid="stSidebar"] [data-testid="stSelectbox"] svg {{ color: {NAVY} !important; fill: {NAVY}; }}
[data-testid="stSidebar"] [data-testid="stSelectbox"] {{ margin-bottom: .6rem; }}
.sb-brand {{ display:flex; align-items:center; gap:.7rem; padding:.2rem 0 1rem 0; }}
.sb-brand .logo {{ width:42px; height:42px; border-radius:12px; background:linear-gradient(135deg,#818CF8,{PRIMARY});
    display:flex; align-items:center; justify-content:center; font-size:22px; }}
.sb-brand .nm {{ font-weight:800; font-size:1.05rem; color:#fff; line-height:1.1; }}
.sb-badge {{ display:inline-block; margin-top:4px; font-size:.68rem; font-weight:700; padding:2px 9px; border-radius:999px;
    background:#10B981; color:#fff !important; }}
.sb-section {{ font-size:.72rem; text-transform:uppercase; letter-spacing:.08em; color:#A5B4FC !important;
    margin:.9rem 0 .2rem .4rem; font-weight:700; }}
.sb-user {{ display:flex; align-items:center; gap:.7rem; padding:.8rem; border-radius:14px; background:rgba(255,255,255,0.06); margin-top:1rem; }}
.sb-user .av {{ width:38px; height:38px; border-radius:50%; background:#C7D2FE; color:{NAVY} !important; display:flex;
    align-items:center; justify-content:center; font-weight:800; }}
.sb-user .n {{ font-weight:700; color:#fff !important; font-size:.9rem; }}
.sb-user .r {{ font-size:.75rem; color:#A5B4FC !important; }}

/* ---------- tombol utama ---------- */
.stButton button[kind="primary"], [data-testid="stBaseButton-primary"],
.stDownloadButton button, .stFormSubmitButton button {{
    background: linear-gradient(90deg, {PRIMARY} 0%, #6366F1 100%); border: none; color: #fff;
    border-radius: 12px; font-weight: 700; padding: .55rem 1.2rem; box-shadow: 0 6px 16px rgba(79,70,229,.25);
}}
.stButton button[kind="secondary"] {{ border-radius: 12px; border-color: #C7D2FE; color: {PRIMARY}; font-weight: 600; }}

/* ---------- kartu ---------- */
.card {{ background:#fff; border-radius:18px; padding:1.2rem 1.3rem; box-shadow:0 4px 20px rgba(30,27,75,.06);
    border:1px solid #EEF0F8; height:100%; }}
.card h4 {{ margin:0 0 .6rem 0; font-size:1rem; }}
div[class*="st-key-card"] {{ background:#fff; border-radius:18px; padding:1.1rem 1.2rem 1.2rem 1.2rem;
    box-shadow:0 4px 20px rgba(30,27,75,.06); border:1px solid #EEF0F8; }}
.metric {{ display:flex; align-items:center; gap:1rem; background:#fff; border-radius:18px; padding:1.1rem 1.2rem;
    box-shadow:0 4px 20px rgba(30,27,75,.06); border:1px solid #EEF0F8; }}
.metric .ic {{ width:50px; height:50px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:24px; }}
.metric .v {{ font-size:1.6rem; font-weight:800; color:{NAVY}; line-height:1.1; }}
.metric .l {{ font-size:.82rem; color:#64748B; }}
.page-title h1 {{ font-size:1.65rem; margin:0; }}
.page-title p {{ color:#64748B; margin:.2rem 0 0 0; font-size:.92rem; }}
.pill {{ display:inline-block; padding:3px 11px; border-radius:999px; font-size:.75rem; font-weight:700; margin-right:6px; }}
.pill.lv1 {{ background:#DCFCE7; color:#15803D; }} .pill.lv2 {{ background:#FEF3C7; color:#B45309; }}
.pill.lv3 {{ background:#FEE2E2; color:#B91C1C; }} .pill.el {{ background:#EEF2FF; color:{PRIMARY_DARK}; }}
.info-box {{ background:#EEF2FF; border-radius:14px; padding:.9rem 1.1rem; color:{NAVY}; border:1px solid #E0E7FF; font-size:.92rem; }}
.code-box {{ background:#F1F5F9; border-radius:12px; padding:.9rem 1.1rem; font-family:'JetBrains Mono',monospace;
    font-size:.88rem; color:#0F172A; white-space:pre; overflow-x:auto; margin:.6rem 0 1rem 0; }}
.kode-kelas {{ font-family:'JetBrains Mono',monospace; font-size:2rem; font-weight:800; letter-spacing:.12em; color:{PRIMARY};
    background:#EEF2FF; border:2px dashed #A5B4FC; border-radius:16px; padding:.7rem 1rem; text-align:center; }}

/* ---------- landing ---------- */
.nav {{ display:flex; align-items:center; justify-content:space-between; padding:.4rem 0 1rem 0; }}
.brand {{ display:flex; align-items:center; gap:.7rem; }}
.brand .logo {{ width:46px; height:46px; border-radius:14px; background:linear-gradient(135deg,#818CF8,{PRIMARY});
    display:flex; align-items:center; justify-content:center; font-size:24px; }}
.brand .t1 {{ font-weight:800; font-size:1.25rem; color:{NAVY}; line-height:1.1; }}
.brand .t2 {{ font-size:.8rem; color:#475569; }}
.hero {{ background: radial-gradient(circle at 80% 20%, #DDD6FE 0%, transparent 45%),
    linear-gradient(135deg, #EEF2FF 0%, #F5F3FF 60%, #FFFFFF 100%); border-radius:28px; padding:2.4rem 2.6rem;
    display:flex; align-items:center; gap:2rem; }}
.hero .chip {{ display:inline-block; background:{PRIMARY}; color:#fff; padding:5px 14px; border-radius:999px; font-size:.8rem; font-weight:700; }}
.hero h1 {{ font-size:2.9rem; line-height:1.08; margin:.8rem 0 .6rem 0; color:{NAVY}; }}
.hero p {{ font-size:1.05rem; color:#334155; max-width:520px; }}
.hero b {{ color:{PRIMARY}; font-style:italic; }}
.role-card {{ display:flex; gap:1.1rem; align-items:center; }}
.role-card .ill {{ width:92px; height:92px; flex-shrink:0; border-radius:22px; display:flex; align-items:center; justify-content:center; font-size:48px; }}
.role-card h3 {{ margin:0; font-size:1.35rem; }}
.role-card p {{ margin:.25rem 0 0 0; color:#475569; font-size:.93rem; }}
.feat {{ display:flex; gap:.7rem; align-items:flex-start; }}
.feat .fi {{ font-size:22px; width:40px; height:40px; border-radius:12px; background:#EEF2FF; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
.feat .ft {{ font-weight:700; color:{NAVY}; font-size:.86rem; }}
.feat .fd {{ color:#64748B; font-size:.76rem; }}
.tips li {{ font-size:.86rem; color:#334155; margin-bottom:.3rem; }}
.step {{ display:flex; gap:.8rem; align-items:center; padding:.7rem .9rem; border-radius:14px; background:#F8FAFC; margin-bottom:.5rem; border:1px solid #EEF0F8; }}
.step .no {{ width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:800; color:#fff; }}
[data-testid="stElementContainer"]:has([data-testid="stRadio"]), .stRadio,
[data-testid="stRadioGroup"], [data-testid="stRadioGroup"] > div {{ width:100% !important; }}
[data-testid="stRadioOption"] {{ background:#fff; border:1.5px solid #E2E8F0; border-radius:12px;
    padding:.6rem .9rem; margin-bottom:.45rem; width:100%; max-width:100%; }}
[data-testid="stRadioOption"]:has(input:checked) {{ border-color:{PRIMARY}; background:#EEF2FF; }}
[data-testid="stTabs"] button[aria-selected="true"] {{ color:{PRIMARY}; }}
[data-testid="stMetric"] {{ background:#fff; border-radius:16px; padding:.8rem 1rem; border:1px solid #EEF0F8; }}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def hide_sidebar():
    st.markdown("""<style>[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"] {display:none;}</style>""", unsafe_allow_html=True)


def e(t):
    return html.escape(str(t))


def page_title(judul, sub=""):
    st.markdown(f'<div class="page-title"><h1>{e(judul)}</h1><p>{e(sub)}</p></div>', unsafe_allow_html=True)


def metric(icon, nilai, label, bg="#EEF2FF"):
    st.markdown(f'<div class="metric"><div class="ic" style="background:{bg}">{icon}</div>'
                f'<div><div class="v">{e(nilai)}</div><div class="l">{e(label)}</div></div></div>',
                unsafe_allow_html=True)


def sidebar_brand(portal, warna="#10B981"):
    st.sidebar.markdown(
        f'<div class="sb-brand"><div class="logo">🧠</div><div><div class="nm">Intelligent STEM</div>'
        f'<span class="sb-badge" style="background:{warna}">{e(portal)}</span></div></div>',
        unsafe_allow_html=True)


def sidebar_user(nama, peran):
    inisial = "".join(p[0] for p in nama.split()[:2]).upper()
    st.sidebar.markdown(f'<div class="sb-user"><div class="av">{e(inisial)}</div><div><div class="n">{e(nama)}</div>'
                        f'<div class="r">{e(peran)}</div></div></div>', unsafe_allow_html=True)


HERO_SVG = """
<svg viewBox="0 0 420 300" width="100%" style="max-width:430px" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="scr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6366F1"/><stop offset="1" stop-color="#312E81"/></linearGradient>
    <linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E0E7FF"/><stop offset="1" stop-color="#A5B4FC"/></linearGradient>
  </defs>
  <circle cx="70" cy="60" r="26" fill="#2DD4BF" opacity=".9"/><text x="70" y="69" font-size="26" text-anchor="middle" fill="#fff">⚛</text>
  <circle cx="200" cy="34" r="24" fill="#A855F7" opacity=".9"/><text x="200" y="42" font-size="18" text-anchor="middle" fill="#fff" font-family="monospace" font-weight="700">&lt;/&gt;</text>
  <circle cx="310" cy="40" r="22" fill="#38BDF8" opacity=".9"/><text x="310" y="48" font-size="20" text-anchor="middle" fill="#fff">⚗</text>
  <rect x="80" y="80" width="270" height="170" rx="16" fill="url(#bd)"/>
  <rect x="94" y="94" width="242" height="142" rx="10" fill="url(#scr)"/>
  <rect x="112" y="118" width="86" height="86" rx="14" fill="none" stroke="#C7D2FE" stroke-width="3"/>
  <g stroke="#C7D2FE" stroke-width="3">
    <line x1="126" y1="110" x2="126" y2="118"/><line x1="155" y1="110" x2="155" y2="118"/><line x1="184" y1="110" x2="184" y2="118"/>
    <line x1="126" y1="204" x2="126" y2="212"/><line x1="155" y1="204" x2="155" y2="212"/><line x1="184" y1="204" x2="184" y2="212"/>
  </g>
  <text x="155" y="173" text-anchor="middle" font-size="34" font-weight="800" fill="#fff" font-family="sans-serif">AI</text>
  <rect x="216" y="120" width="102" height="16" rx="6" fill="#818CF8"/>
  <rect x="216" y="146" width="80" height="12" rx="6" fill="#A5B4FC"/>
  <rect x="216" y="168" width="96" height="12" rx="6" fill="#A5B4FC"/>
  <rect x="216" y="190" width="70" height="12" rx="6" fill="#A5B4FC"/>
  <rect x="40" y="250" width="350" height="16" rx="8" fill="#C7D2FE"/>
  <circle cx="352" cy="230" r="34" fill="#fff" stroke="#E0E7FF" stroke-width="3"/>
  <path d="M336 230 l11 11 l21 -23" stroke="#22C55E" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  <polygon points="300,72 360,58 420,72 360,86" fill="#1E1B4B"/><rect x="352" y="80" width="16" height="16" fill="#1E1B4B"/>
  <line x1="410" y1="74" x2="410" y2="104" stroke="#F59E0B" stroke-width="3"/><circle cx="410" cy="106" r="4" fill="#F59E0B"/>
</svg>
"""

FITUR_LANDING = [
    ("🖥️", "Asesmen Adaptif", "Tingkat soal menyesuaikan jawaban siswa"),
    ("🧠", "Analisis Intelligent Hybrid", "GMM + Decision Tree, Random Forest, Gradient Boosting"),
    ("📋", "Profil Belajar", "Kemampuan awal dan preferensi VAK"),
    ("🧩", "Rekomendasi Personal", "Strategi pembelajaran berdiferensiasi"),
    ("🛡️", "Privasi Data", "Data siswa hanya untuk keperluan pembelajaran"),
]
