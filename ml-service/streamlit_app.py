"""Streamlit entry point for the GymSense level recommender demo."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Streamlit Cloud menjalankan skrip dengan cwd di root repo, jadi folder ini
# harus ada di sys.path agar predictor.py dan feature_schema.py bisa diimpor.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from feature_schema import CLASS_NAMES, GOAL_LABELS, WORKOUT_TYPES  # noqa: E402
from predictor import GymPredictor  # noqa: E402

LEVEL_BLURB: dict[str, str] = {
    "Beginner": "Fondasi gerakan dulu: volume rendah, tempo terkontrol, fokus teknik.",
    "Intermediate": "Rutinitas sudah rutin, siap menambah volume dan intensitas menengah.",
    "Advanced": "Siap intensitas dan volume tinggi, tapi jaga kualitas tidur dan recovery.",
}

LEVEL_TIPS: dict[str, list[str]] = {
    "Beginner": [
        "2-3 sesi per minggu sudah cukup",
        "Latih gerakan dasar: squat, hinge, push, pull",
        "Naikkan beban hanya kalau 2 repetisi terakhir masih rapi",
    ],
    "Intermediate": [
        "3-4 sesi per minggu dengan pembagian otot yang jelas",
        "Tambahkan 1-2 set per minggu selama pemulihan masih oke",
        "Catat beban tiap sesi supaya progres terukur",
    ],
    "Advanced": [
        "4-6 sesi per minggu, atur deload tiap 4-6 minggu",
        "Variasikan intensitas: sesi berat dan sesi ringan bergantian",
        "Pantau tanda kelelahan berlebih sebelum menambah volume",
    ],
}

CSS = """
<style>
    .stApp { background: radial-gradient(circle at 15% 0%, #10162b 0%, #070709 45%, #050506 100%); }
    #MainMenu, footer { visibility: hidden; }
    .gs-hero {
        padding: 28px 30px;
        border-radius: 20px;
        border: 1px solid rgba(129, 140, 248, 0.25);
        background: linear-gradient(140deg, rgba(30, 41, 82, 0.55), rgba(10, 10, 14, 0.85));
        margin-bottom: 22px;
    }
    .gs-kicker {
        font-size: 11px; letter-spacing: .22em; text-transform: uppercase;
        color: #a5b4fc; margin-bottom: 10px;
    }
    .gs-title { font-size: 34px; font-weight: 700; color: #f8fafc; line-height: 1.15; margin: 0; }
    .gs-sub { color: #94a3b8; margin-top: 10px; font-size: 14px; max-width: 620px; }
    .gs-card {
        padding: 22px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.07);
        background: rgba(12, 13, 20, 0.75);
        height: 100%;
    }
    .gs-card-label {
        font-size: 11px; letter-spacing: .16em; text-transform: uppercase;
        color: #94a3b8; margin-bottom: 8px;
    }
    .gs-card-value { font-size: 22px; font-weight: 650; color: #f1f5f9; }
    .gs-level {
        padding: 26px;
        border-radius: 18px;
        border: 1px solid rgba(129, 140, 248, 0.4);
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.32), rgba(12, 13, 20, 0.9));
    }
    .gs-level small {
        display: block; font-size: 11px; letter-spacing: .2em;
        text-transform: uppercase; color: #c7d2fe; margin-bottom: 8px;
    }
    .gs-level strong { font-size: 30px; color: #ffffff; display: block; }
    .gs-level p { color: #cbd5e1; margin: 12px 0 0; font-size: 14px; }
    .gs-match { font-size: 12px; color: #94a3b8; margin-bottom: 4px; }
    div[data-testid="stForm"] {
        border: 1px solid rgba(255, 255, 255, 0.07);
        border-radius: 18px;
        background: rgba(12, 13, 20, 0.6);
        padding: 8px 4px;
    }
</style>
"""


@st.cache_resource(show_spinner=False)
def load_predictor() -> GymPredictor:
    return GymPredictor()


def render_result(result: dict[str, object]) -> None:
    level = str(result["kategori"])
    features = result["features"]
    assert isinstance(features, dict)

    left, right = st.columns([1.4, 1], gap="large")
    with left:
        st.markdown(
            f"""
            <div class="gs-level">
                <small>Level latihan kamu</small>
                <strong>{level}</strong>
                <p>{LEVEL_BLURB.get(level, "")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        frequency = int(features["Workout_Frequency (days/week)"])
        duration = float(features["Session_Duration (hours)"])
        st.markdown(
            f"""
            <div class="gs-card">
                <div class="gs-card-label">Ritme latihan yang cocok</div>
                <div class="gs-card-value">{frequency} hari / minggu</div>
                <div class="gs-card-label" style="margin-top:16px;">Durasi per sesi</div>
                <div class="gs-card-value">± {round(duration * 60)} menit</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    probabilities = result["probabilities"]
    assert isinstance(probabilities, dict)
    with st.expander("Lihat kecocokan tiap level", expanded=True):
        for name in CLASS_NAMES:
            score = float(probabilities.get(name, 0.0))
            st.markdown(
                f'<div class="gs-match">{name} · {score * 100:.0f}%</div>',
                unsafe_allow_html=True,
            )
            st.progress(min(max(score, 0.0), 1.0))

    st.markdown("#### Langkah berikutnya")
    for tip in LEVEL_TIPS.get(level, []):
        st.markdown(f"- {tip}")

    with st.expander("Rincian data yang dipakai"):
        rows = result["fitur_model"]
        assert isinstance(rows, list)
        st.table(
            [
                {"Komponen": row["label"], "Nilai": str(row["value"]), "Sumber": row["source"]}
                for row in rows
            ]
        )
        estimated = result["estimated"]
        adjusted = result["adjusted"]
        if estimated:
            st.caption("Diisi otomatis: " + ", ".join(estimated))
        if adjusted:
            st.caption("Disesuaikan ke rentang data latihan: " + ", ".join(adjusted))
        if result.get("catatan"):
            st.caption(str(result["catatan"]))


def main() -> None:
    st.set_page_config(
        page_title="GymSense · Rekomendasi Level Latihan",
        page_icon="🏋️",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)

    try:
        predictor = load_predictor()
    except Exception as error:
        st.error("Program latihan belum bisa dijalankan. Coba muat ulang halaman.")
        st.caption(str(error))
        st.stop()

    st.markdown(
        """
        <div class="gs-hero">
            <div class="gs-kicker">GymSense</div>
            <p class="gs-title">Temukan level latihan yang pas untukmu</p>
            <p class="gs-sub">
                Isi profil singkat di bawah. Kami cocokkan dengan pola latihan anggota gym
                lain, lalu tampilkan level, ritme, dan langkah berikutnya.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("profil"):
        col1, col2, col3 = st.columns(3)
        with col1:
            usia = st.number_input("Usia (tahun)", min_value=14, max_value=80, value=25, step=1)
        with col2:
            berat = st.number_input(
                "Berat badan (kg)", min_value=30.0, max_value=200.0, value=70.0, step=0.5
            )
        with col3:
            tinggi = st.number_input(
                "Tinggi badan (cm)", min_value=120.0, max_value=220.0, value=170.0, step=0.5
            )

        col4, col5 = st.columns(2)
        with col4:
            pengalaman = st.slider(
                "Pengalaman gym (bulan)",
                min_value=0,
                max_value=240,
                value=6,
                step=1,
                help="Belum pernah 0, baru 3 bulan isi 3, sudah bertahun-tahun isi 36 ke atas.",
            )
        with col5:
            tujuan_label = st.selectbox(
                "Tujuan latihan", options=list(GOAL_LABELS.values()), index=0
            )

        with st.expander("Metrik latihan (opsional)"):
            st.caption("Kosongkan saja kalau tidak diukur. Nilainya akan diestimasi dari profilmu.")
            gender = st.radio("Gender", options=["Male", "Female"], horizontal=True)
            workout_choice = st.selectbox(
                "Tipe latihan favorit", options=["Ikuti tujuan", *WORKOUT_TYPES]
            )
            isi_metrik = st.checkbox("Saya ingin mengisi metrik latihan manual")
            manual: dict[str, float | None] = {}
            if isi_metrik:
                m1, m2, m3 = st.columns(3)
                with m1:
                    manual["max_bpm"] = st.number_input(
                        "Max BPM", min_value=100, max_value=230, value=185
                    )
                with m2:
                    manual["avg_bpm"] = st.number_input(
                        "Avg BPM", min_value=80, max_value=210, value=145
                    )
                with m3:
                    manual["resting_bpm"] = st.number_input(
                        "Resting BPM", min_value=35, max_value=120, value=62
                    )
                m4, m5, m6 = st.columns(3)
                with m4:
                    manual["session_duration"] = st.number_input(
                        "Durasi sesi (jam)", min_value=0.25, max_value=4.0, value=1.0, step=0.25
                    )
                with m5:
                    manual["calories_burned"] = st.number_input(
                        "Kalori terbakar", min_value=100.0, max_value=3000.0, value=700.0, step=10.0
                    )
                with m6:
                    manual["fat_percentage"] = st.number_input(
                        "Persentase lemak", min_value=3.0, max_value=60.0, value=20.0, step=0.5
                    )
                m7, m8 = st.columns(2)
                with m7:
                    manual["water_intake"] = st.number_input(
                        "Asupan air (liter)", min_value=0.5, max_value=6.0, value=2.5, step=0.1
                    )
                with m8:
                    manual["workout_frequency"] = st.number_input(
                        "Frekuensi latihan (hari/minggu)", min_value=0, max_value=7, value=3
                    )

        submitted = st.form_submit_button("Lihat rekomendasi", width="stretch")

    if not submitted:
        st.caption("Isi profil lalu tekan **Lihat rekomendasi**.")
        return

    goal_key = next(
        key for key, label in GOAL_LABELS.items() if label == tujuan_label
    )
    payload: dict[str, object] = {
        "usia": int(usia),
        "berat": float(berat),
        "tinggi": float(tinggi),
        "pengalaman_bulan": int(pengalaman),
        "tujuan": goal_key,
        "gender": gender,
        "workout_type": None if workout_choice == "Ikuti tujuan" else workout_choice,
    }
    payload.update(manual)

    try:
        result = predictor.predict(payload)
    except Exception as error:
        st.error("Rekomendasi gagal dibuat. Coba ubah sedikit isian profilmu.")
        st.caption(str(error))
        return

    st.divider()
    render_result(result)


main()
