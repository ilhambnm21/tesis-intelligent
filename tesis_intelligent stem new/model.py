"""Mesin Intelligent Hybrid: GMM untuk penemuan pola + voting ensemble (DT, RF, GB) untuk klasifikasi profil."""
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from bank import DIM_NAMA

FITUR = ["skor", "v", "a", "k"]
MIN_DATA = 15
RANDOM_STATE = 42

# ---------------- kriteria profil ----------------
BATAS_KEMAMPUAN = (40, 70)  # < 40 rendah, 40–69,9 sedang, >= 70 tinggi


def kategori_kemampuan(skor):
    if skor is None or pd.isna(skor):
        return "-"
    if skor < BATAS_KEMAMPUAN[0]:
        return "Rendah"
    if skor < BATAS_KEMAMPUAN[1]:
        return "Sedang"
    return "Tinggi"


REKOMENDASI_KEMAMPUAN = {
    "Rendah": {
        "konten": "Penguatan konsep dasar dengan contoh konkret dan latihan bertahap (scaffolding).",
        "proses": "Pendampingan intensif guru atau tutor sebaya; tugas dipecah menjadi langkah kecil.",
        "produk": "Produk sederhana dengan panduan terstruktur, misalnya melengkapi algoritma rumpang.",
    },
    "Sedang": {
        "konten": "Materi reguler sesuai capaian pembelajaran dengan latihan bervariasi.",
        "proses": "Kerja kelompok heterogen dan diskusi pemecahan masalah.",
        "produk": "Proyek mini dengan rubrik jelas, misalnya membuat flowchart dari masalah sehari-hari.",
    },
    "Tinggi": {
        "konten": "Pengayaan: masalah terbuka, studi kasus, dan tantangan pemrograman.",
        "proses": "Belajar mandiri terarah dan peran sebagai tutor sebaya.",
        "produk": "Proyek kreatif, misalnya membuat program atau animasi interaktif sederhana.",
    },
}

REKOMENDASI_GAYA = {
    "V": {"strategi": "Pembelajaran visual",
          "media": "Infografis, flowchart berwarna, video animasi, peta konsep, dan simulasi visual.",
          "aktivitas": "Membuat peta konsep, menggambar diagram alir, menganalisis grafik data."},
    "A": {"strategi": "Pembelajaran auditori-diskusi",
          "media": "Penjelasan lisan, podcast pembelajaran, video bernarasi, dan diskusi kelas.",
          "aktivitas": "Diskusi kelompok, presentasi lisan, menjelaskan algoritma kepada teman."},
    "K": {"strategi": "Pembelajaran kinestetik-praktik",
          "media": "Unplugged activity, kartu algoritma, praktik langsung di komputer, robotik sederhana.",
          "aktivitas": "Praktik coding, simulasi bermain peran algoritma, eksperimen langsung."},
}

STRATEGI_PILIHAN = [
    "Remedial terbimbing + media visual",
    "Remedial terbimbing + diskusi",
    "Remedial terbimbing + praktik langsung",
    "Reguler + media visual",
    "Reguler + diskusi kelompok",
    "Reguler + praktik langsung",
    "Pengayaan + proyek visual",
    "Pengayaan + presentasi/diskusi",
    "Pengayaan + proyek praktik",
]


def strategi_otomatis(kemampuan, gaya):
    awal = {"Rendah": "Remedial terbimbing", "Sedang": "Reguler", "Tinggi": "Pengayaan"}.get(kemampuan, "Reguler")
    akhir = {
        "Rendah": {"V": "media visual", "A": "diskusi", "K": "praktik langsung"},
        "Sedang": {"V": "media visual", "A": "diskusi kelompok", "K": "praktik langsung"},
        "Tinggi": {"V": "proyek visual", "A": "presentasi/diskusi", "K": "proyek praktik"},
    }.get(kemampuan, {}).get(gaya, "diskusi kelompok")
    return f"{awal} + {akhir}"


def rekomendasi(kemampuan, gaya):
    rk = REKOMENDASI_KEMAMPUAN.get(kemampuan, REKOMENDASI_KEMAMPUAN["Sedang"])
    rg = REKOMENDASI_GAYA.get(gaya, REKOMENDASI_GAYA["V"])
    return {**rk, **rg, "ringkas": strategi_otomatis(kemampuan, gaya)}


# ---------------- data siap olah ----------------
def siap_olah(df):
    return df.dropna(subset=FITUR).copy()


def _fitur(df):
    X = df[FITUR].astype(float).values.copy()
    X[:, 1:] = (X[:, 1:] - 1) / 4 * 100  # skala VAK 1–5 → 0–100
    return X


# ---------------- GMM ----------------
TIPE_KOVARIANS = ["full", "tied", "diag", "spherical"]


def jalankan_gmm(df, k_min=2, k_max=6):
    """Pemilihan model GMM: kombinasi jumlah klaster (K) dan tipe kovarians dengan BIC terkecil."""
    X = _fitur(df)
    Xs = StandardScaler().fit_transform(X)
    hasil = []
    model_terbaik, bic_terbaik = None, np.inf
    for cov in TIPE_KOVARIANS:
        for k in range(k_min, min(k_max, len(df) - 1) + 1):
            g = GaussianMixture(n_components=k, covariance_type=cov, random_state=RANDOM_STATE, n_init=5).fit(Xs)
            lab = g.predict(Xs)
            sil = silhouette_score(Xs, lab) if len(set(lab)) > 1 else np.nan
            bic = g.bic(Xs)
            hasil.append({"Kovarians": cov, "K": k, "BIC": bic, "AIC": g.aic(Xs), "Silhouette": sil})
            if bic < bic_terbaik:
                bic_terbaik, model_terbaik = bic, g
    label = model_terbaik.predict(Xs)
    prob = model_terbaik.predict_proba(Xs).max(axis=1)

    # urutkan klaster berdasarkan rata-rata skor kemampuan agar penomoran stabil
    urut = pd.Series(X[:, 0]).groupby(label).mean().sort_values().index.tolist()
    peta = {lama: baru + 1 for baru, lama in enumerate(urut)}
    label = np.array([peta[l] for l in label])

    pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(Xs)
    P = pca.transform(Xs)
    out = df.copy()
    out["klaster"] = label
    out["prob_klaster"] = prob
    out["pc1"], out["pc2"] = P[:, 0], P[:, 1]
    return {
        "data": out,
        "seleksi": pd.DataFrame(hasil),
        "k": model_terbaik.n_components,
        "kovarians": model_terbaik.covariance_type,
        "bic": bic_terbaik,
        "silhouette": silhouette_score(Xs, label) if len(set(label)) > 1 else np.nan,
        "varian_pca": pca.explained_variance_ratio_,
    }


def interpretasi_klaster(data):
    rows = []
    for kl, g in data.groupby("klaster"):
        skor = g["skor"].mean()
        vak = {"V": g["v"].mean(), "A": g["a"].mean(), "K": g["k"].mean()}
        dom = max(vak, key=vak.get)
        kem = kategori_kemampuan(skor)
        rows.append({
            "Klaster": int(kl), "Jumlah": len(g), "Rerata Skor": round(skor, 1),
            "Kemampuan": kem, "V": round(vak["V"], 2), "A": round(vak["A"], 2), "K": round(vak["K"], 2),
            "Gaya Dominan": DIM_NAMA[dom], "kode_gaya": dom,
            "Label Profil": f"Kemampuan {kem} – {DIM_NAMA[dom]}",
            "Strategi": strategi_otomatis(kem, dom),
        })
    return pd.DataFrame(rows)


# ---------------- validasi profil ----------------
def validasi_profil(data):
    """Kesesuaian klaster GMM dengan kriteria teoretis (kategori kemampuan × gaya dominan)."""
    d = data.copy()
    d["kemampuan"] = d["skor"].apply(kategori_kemampuan)
    tab_kem = pd.crosstab(d["klaster"], d["kemampuan"]).reindex(columns=["Rendah", "Sedang", "Tinggi"], fill_value=0)
    tab_gaya = pd.crosstab(d["klaster"], d["dominan"].map(DIM_NAMA))
    kemurnian = tab_kem.max(axis=1).sum() / tab_kem.values.sum()
    return tab_kem, tab_gaya, kemurnian


# ---------------- klasifikasi & voting ----------------
def model_klasifikasi():
    dt = DecisionTreeClassifier(max_depth=5, random_state=RANDOM_STATE)
    rf = RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE)
    gb = GradientBoostingClassifier(random_state=RANDOM_STATE)
    vote = VotingClassifier([("dt", dt), ("rf", rf), ("gb", gb)], voting="soft")
    return {"Decision Tree": dt, "Random Forest": rf, "Gradient Boosting": gb, "Voting Ensemble": vote}


def evaluasi_klasifikasi(data, n_fold=5):
    X = _fitur(data)
    y = data["klaster"].values
    n_fold = max(2, min(n_fold, int(pd.Series(y).value_counts().min())))
    cv = StratifiedKFold(n_splits=n_fold, shuffle=True, random_state=RANDOM_STATE)
    hasil, prediksi = [], {}
    for nama, m in model_klasifikasi().items():
        pred = cross_val_predict(m, X, y, cv=cv)
        prediksi[nama] = pred
        hasil.append({
            "Model": nama,
            "Akurasi": accuracy_score(y, pred),
            "Presisi": precision_score(y, pred, average="macro", zero_division=0),
            "Recall": recall_score(y, pred, average="macro", zero_division=0),
            "F1-score": f1_score(y, pred, average="macro", zero_division=0),
        })
    tabel = pd.DataFrame(hasil).sort_values("Akurasi", ascending=False).reset_index(drop=True)
    terbaik = tabel.iloc[0]["Model"]
    labels = sorted(set(y))
    cm = confusion_matrix(y, prediksi[terbaik], labels=labels)
    rf = RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE).fit(X, y)
    penting = pd.DataFrame({"Fitur": ["Skor kemampuan", "Visual", "Auditori", "Kinestetik"],
                            "Kepentingan": rf.feature_importances_}).sort_values("Kepentingan")
    return {"tabel": tabel, "terbaik": terbaik, "cm": cm, "labels": labels, "n_fold": n_fold,
            "penting": penting, "prediksi": prediksi}


# ---------------- analisis instrumen ----------------
def cronbach_alpha(items):
    items = np.asarray(items, dtype=float)
    k = items.shape[1]
    if k < 2 or len(items) < 3:
        return np.nan
    var_item = items.var(axis=0, ddof=1).sum()
    var_total = items.sum(axis=1).var(ddof=1)
    return k / (k - 1) * (1 - var_item / var_total) if var_total > 0 else np.nan


def kategori_alpha(a):
    if pd.isna(a):
        return "-"
    if a >= 0.9:
        return "Sangat tinggi"
    if a >= 0.7:
        return "Tinggi"
    if a >= 0.6:
        return "Cukup"
    return "Rendah"


def kategori_persen(p):
    if p >= 81:
        return "Sangat Layak / Sangat Praktis"
    if p >= 61:
        return "Layak / Praktis"
    if p >= 41:
        return "Cukup"
    if p >= 21:
        return "Kurang"
    return "Sangat Kurang"
