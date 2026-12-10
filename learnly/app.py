
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from recommend_v5 import recommend_for_student


st.set_page_config(
    page_title="Learnly - Smart Learning",
    page_icon="📚",
    layout="wide"
)

# =========================
# HEADER
# =========================

st.title("📚 Learnly")
st.subheader("Smart Personalized Learning Recommendation")

st.write(
    "Sistem rekomendasi materi pembelajaran "
    "berbasis DeepFM dengan adaptive difficulty."
)

st.divider()

# =========================
# INPUT SISWA
# =========================

st.header("Cari Rekomendasi Siswa")
nama = st.text_input("Masukkan nama siswa")
student_id = st.text_input(
    "Masukkan ID siswa",
    value="S0050",
    placeholder="Contoh: S0001"
).strip().upper()

if st.button("Tampilkan Rekomendasi", type="primary"):

    if not student_id:
        st.warning("Masukkan ID siswa terlebih dahulu.")

    else:
        with st.spinner("Sedang memproses rekomendasi..."):

            try:
                result = recommend_for_student(student_id)

                if result is None:
                    st.error("Data siswa tidak ditemukan.")

                else:
                    profile, recommendations = result

                    # =========================
                    # PROFIL SISWA
                    # =========================

                    st.divider()
                    st.header("Profil Siswa")
                    st.write(f"**Nama Siswa:** {nama.strip() or '-'}")
                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric(
                        "ID Siswa",
                        profile["student_id"]
                    )

                    col2.metric(
                        "Kelas",
                        profile["grade"]
                    )

                    col3.metric(
                        "Nilai Diagnostik",
                        f'{profile["average_score"]:.2f}'
                    )

                    col4.metric(
                        "Jumlah Kandidat",
                        profile["candidate_count"]
                    )

                    st.write(
                        "**Prioritas Kesulitan:**",
                        ", ".join(profile["allowed_difficulty"])
                    )

                    st.write(
                        "**Preferensi Materi:**",
                        profile["preferred_type"]
                    )

                    # =========================
                    # REKOMENDASI
                    # =========================

                    st.divider()
                    st.header("Rekomendasi Materi")

                    for index, item in recommendations.iterrows():

                        with st.container(border=True):

                            st.subheader(
                                f"Peringkat {index + 1} "
                                f"— {item['subject']}"
                            )

                            st.write(
                                f"**Topik:** {item['topic']}"
                            )

                            col1, col2, col3 = st.columns(3)

                            col1.metric(
                                "Jenis Materi",
                                item["material_type"]
                            )

                            col2.metric(
                                "Kesulitan",
                                item["difficulty"]
                            )

                            col3.metric(
                                "Skor DeepFM",
                                f'{item["recommendation_score"]:.4f}'
                            )

                            st.info(
                                f"**Alasan Rekomendasi:** "
                                f'{item["reason"]}'
                            )

                    st.success(
                        "Rekomendasi berhasil dihasilkan!"
                    )

            except Exception as error:
                st.error(f"Terjadi kesalahan: {error}")
                st.exception(error)

st.divider()

st.caption(
    "Learnly | DeepFM Recommendation System"
)
