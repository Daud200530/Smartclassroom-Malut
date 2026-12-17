from datetime import date
from html import escape
import streamlit as st
from components.ui import header, html, grid, stat_card, card, item, badge, tanggal_id
from services.absensi_db import db_tersedia, info_mahasiswa, riwayat_absensi

user = st.session_state.get("user") or {}
anak_nim = user.get("anak_nim")

if not anak_nim:
    header("Absensi", "Pantau kehadiran anak Anda")
    st.info("Akun orang tua ini belum terhubung ke NIM anak. Silakan daftar akun orang tua baru dengan mengisi NIM Anak.")
    st.stop()

if not db_tersedia():
    header("Absensi", f"Kehadiran anak · NIM {escape(str(anak_nim))}")
    st.error("Database absensi tidak ditemukan.")
    st.stop()

mhs = info_mahasiswa(anak_nim)
nama_anak = mhs["nama"] if mhs else f"NIM {anak_nim}"
header("Absensi", f"Kehadiran {escape(nama_anak)} · NIM {escape(str(anak_nim))}")

if mhs is None:
    st.warning(f"Data mahasiswa dengan NIM {anak_nim} belum terdaftar di sistem wajah.")

KIND = {"Hadir": "success", "Izin": "warning", "Sakit": "warning", "Alpha": "danger"}


@st.fragment(run_every=10)
def status_hari_ini():
    today_iso = date.today().isoformat()
    riwayat_list = riwayat_absensi(anak_nim, limit=30)
    hari_ini = next((r for r in riwayat_list if r["tanggal"] == today_iso), None)

    if hari_ini is None:
        judul, sub, b = "Belum absen hari ini", "Anak belum melakukan absensi wajah hari ini", badge("Belum absen", "muted", dot=True)
    elif hari_ini["status"] == "Hadir":
        judul, sub, b = f"{escape(nama_anak)} hadir hari ini", f"Tercatat pukul {hari_ini['waktu']}", badge("Hadir", "success", dot=True)
    else:
        st_val = hari_ini["status"]
        judul, sub, b = f"{escape(nama_anak)} tidak masuk", f"{st_val} · pukul {hari_ini['waktu']}", badge(st_val, KIND.get(st_val, "warning"), dot=True)

    rows = item(judul, sub, b)
    html(card("Status hari ini", f"<div class='muted sm' style='margin-top:-6px'>{tanggal_id(date.today())}</div>{rows}",
              "Diperbarui otomatis", right_muted=True))


status_hari_ini()

riwayat = riwayat_absensi(anak_nim, limit=100)
hadir = sum(1 for r in riwayat if r["status"] == "Hadir")
izin = sum(1 for r in riwayat if r["status"] in ("Izin", "Sakit"))
alpha = sum(1 for r in riwayat if r["status"] == "Alpha")
persen = f"{round(hadir / len(riwayat) * 100)}%" if riwayat else "-"

html("<div style='height:20px'></div>")
html(grid(4,
    stat_card("Kehadiran", persen, f"dari {len(riwayat)} hari tercatat", "calendar"),
    stat_card("Hadir", hadir, "&nbsp;", "check"),
    stat_card("Izin / sakit", izin, "&nbsp;", "file"),
    stat_card("Alpha", alpha, "&nbsp;", "clock"),
))

if riwayat:
    isi = "".join(
        item(tanggal_id(date.fromisoformat(r["tanggal"])), f"Pukul {r['waktu']}",
             badge(r["status"], KIND.get(r["status"], "muted"), dot=True), flat=True)
        for r in riwayat[:30])
else:
    isi = "<div class='muted'>Belum ada riwayat absensi.</div>"
html(card("Riwayat absensi", isi, "30 catatan terakhir", right_muted=True))
