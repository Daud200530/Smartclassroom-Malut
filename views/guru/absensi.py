from datetime import date
import pandas as pd
import streamlit as st
from components.ui import header, html, grid, stat_card, tanggal_id
from services.absensi_db import DB_PATH, db_tersedia, rekap_tanggal, riwayat_absensi

header("Absensi", "Rekap kehadiran dari pengenalan wajah")

if not db_tersedia():
    st.error("Database absensi tidak tersedia. Pastikan backend aktif (`FACE_API_URL`) atau `SMART_DB_PATH` sesuai.")
    st.caption(f"Lokasi DB lokal: {DB_PATH}")
    st.stop()

tab_harian, tab_riwayat = st.tabs(["Rekap harian", "Semua riwayat"])

with tab_harian:
    tgl = st.date_input("Tanggal", value=date.today())
    rekap = rekap_tanggal(tgl.isoformat())
    total = len(rekap)
    belum = sum(1 for r in rekap if r["status"] == "Belum absen")
    hadir = total - belum
    persen = round(hadir / total * 100) if total else 0

    html(grid(
        3,
        stat_card("Hadir", hadir, f"Dari {total} mahasiswa terdaftar", "check"),
        stat_card("Belum absen", belum, tanggal_id(tgl), "clock"),
        stat_card("Kehadiran", f"{persen}%", "Pada tanggal terpilih", "trend"),
    ))

    if total:
        df = pd.DataFrame(rekap).rename(
            columns={"nim": "NIM", "nama": "Nama", "waktu": "Waktu", "status": "Status"}
        )[["NIM", "Nama", "Status", "Waktu"]]
        df["Waktu"] = df["Waktu"].fillna("-")
        st.dataframe(df, hide_index=True, width="stretch",
                     alt=f"Rekap kehadiran mahasiswa tanggal {tgl.isoformat()}")
        st.download_button(
            "Unduh CSV", df.to_csv(index=False).encode("utf-8"),
            file_name=f"absensi_{tgl.isoformat()}.csv", mime="text/csv",
        )
    else:
        st.info("Belum ada mahasiswa terdaftar.")

with tab_riwayat:
    semua = riwayat_absensi()
    if not semua:
        st.info("Belum ada riwayat absensi.")
    else:
        df = pd.DataFrame(semua).rename(columns={
            "tanggal": "Tanggal", "waktu": "Waktu", "nim": "NIM", "nama": "Nama", "status": "Status"})
        st.dataframe(df, hide_index=True, width="stretch",
                     alt="Semua riwayat absensi wajah mahasiswa")
        st.caption(f"{len(df)} catatan terbaru.")
