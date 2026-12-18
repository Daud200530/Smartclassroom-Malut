import streamlit as st
from datetime import date
from services.db import get_rekomendasi

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]

def tanggal_id(d=None):
    d = d or date.today()
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"

# ===== Ikon (lucide) =====
ICONS = {
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "clipboard": '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4M12 16h4M8 11h.01M8 16h.01"/>',
    "calendar": '<path d="M8 2v4M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/><path d="m9 16 2 2 4-4"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "cap": '<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8M16 13H8M16 17H8"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
}

def icon(name, size=20):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
            f'stroke-linejoin="round">{ICONS[name]}</svg>')

def html(s):
    st.markdown(s, unsafe_allow_html=True)

# ===== CSS =====
def inject_css():
    html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&display=swap');
html, body, .stApp, p, h1, h2, h3, h4, label, input, textarea, button {font-family: 'Outfit', sans-serif;}
/* JANGAN sembunyikan stToolbar: tombol buka sidebar ada di dalamnya */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"],
[data-testid="stToolbarActions"], [data-testid="stDecoration"] {display: none;}
[data-testid="stExpandSidebarButton"] {display: flex !important; visibility: visible !important;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 2.2rem; max-width: 1150px;}
h1 {font-weight: 600; letter-spacing: -0.01em; color: #151a3a;}
h1 a, h2 a, h3 a {display: none !important;}

/* sidebar */
section[data-testid="stSidebar"] * {color: #fff;}
/* sembunyikan hanya tombol tutup; tombol buka sidebar tetap ada */
[data-testid="stSidebarCollapseButton"] {display: none !important;}
[data-testid="stSidebarNav"]::before {content: "Learnly"; display: block; padding: 1.2rem 1.5rem 0.6rem; font-size: 1.7rem; font-weight: 600; color: #fff;}
[data-testid="stSidebarNavLink"] {border-radius: 8px; padding: 0.45rem 0.75rem; color: rgba(255,255,255,.7);}
[data-testid="stSidebarNavLink"]:hover {background: rgba(255,255,255,.08);}
[data-testid="stSidebarNavLink"][aria-current="page"] {background: rgba(255,255,255,.12); font-weight: 500;}

/* tombol */
button[kind="primary"] {background: #111845; border-color: #111845; border-radius: 8px;}
button[kind="primary"]:hover {background: #1c2563; border-color: #1c2563;}
button[kind="secondary"] {border-radius: 8px; border-color: #e5e7ef;}
div[data-testid="stVerticalBlockBorderWrapper"] {background: #fff; border: 1px solid #e5e7ef !important; border-radius: 12px; box-shadow: 0 1px 2px rgba(17,24,69,.05);}
div[data-testid="stMetric"] {background: #fff; padding: 14px 18px; border-radius: 12px; border: 1px solid #e5e7ef;}

/* grid + kartu */
.grid {display: grid; gap: 20px; margin-bottom: 20px;}
.g2 {grid-template-columns: repeat(2, 1fr);}
.g3 {grid-template-columns: repeat(3, 1fr);}
.g4 {grid-template-columns: repeat(4, 1fr);}
@media (max-width: 900px) {.g2, .g3, .g4 {grid-template-columns: 1fr;}}
.card {background: #fff; border: 1px solid #e5e7ef; border-radius: 14px; box-shadow: 0 1px 3px rgba(17,24,69,.07); padding: 22px 24px;}
.card-head {display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;}
.card-head h3 {margin: 0; padding: 0; font-size: 19px; font-weight: 600; color: #151a3a;}
.card-right {font-size: 14px; font-weight: 500; color: #111845;}
.card-right.m {color: #646b88; font-weight: 400;}

/* kartu statistik */
.stat-top {display: flex; justify-content: space-between; align-items: flex-start;}
.stat-val {font-size: 38px; font-weight: 600; color: #151a3a; line-height: 1.15; margin: 6px 0 8px;}
.stat-ic {width: 42px; height: 42px; border-radius: 10px; background: #f6f7fb; color: #646b88; display: flex; align-items: center; justify-content: center; flex: none;}

/* baris daftar */
.item {display: flex; justify-content: space-between; align-items: center; gap: 12px; background: #f6f7fb; border-radius: 10px; padding: 12px 16px; margin-top: 10px;}
.item.flat {background: none; border-radius: 0; padding: 12px 0; margin: 0;}
.item.flat + .item.flat {border-top: 1px solid #e5e7ef;}
.left {display: flex; gap: 12px; align-items: center; min-width: 0;}
.ic-box {width: 42px; height: 42px; border-radius: 10px; background: #f6f7fb; color: #646b88; display: flex; align-items: center; justify-content: center; flex: none;}
.t {font-weight: 500; font-size: 15px; color: #151a3a; line-height: 1.3;}
.s {font-size: 13px; color: #646b88;}
.muted {color: #646b88; font-size: 14px;}
.sm {font-size: 13px;}

/* progres */
.prog {margin-top: 16px;}
.prog-head {display: flex; justify-content: space-between; font-size: 15px; margin-bottom: 7px; color: #151a3a;}
.prog-head b {font-weight: 600;}
.bar {height: 8px; background: #e5e7ef; border-radius: 99px; overflow: hidden;}
.bar > div {height: 8px; background: #111845; border-radius: 99px;}

/* badge */
.badge {display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 6px; font-size: 13px; font-weight: 500; white-space: nowrap;}
.dot {width: 6px; height: 6px; border-radius: 50%; background: currentColor; display: inline-block;}
.b-muted {background: #f6f7fb; color: #646b88;}
.b-success {background: #e6f4ee; color: #0b6b4b;}
.b-warning {background: #fdf3dc; color: #8a5300;}
.b-danger {background: #fdebe9; color: #a32a22;}
</style>""")

# ===== Komponen HTML =====
def header(title, subtitle=""):
    st.title(title)
    if subtitle:
        html(f"<p class='muted' style='margin-top:-0.7rem;font-size:16px'>{subtitle}</p>")

def badge(text, kind="muted", dot=False):
    d = "<i class='dot'></i>" if dot else ""
    return f"<span class='badge b-{kind}'>{d}{text}</span>"

def progress_bar(value):
    return f"<div class='bar'><div style='width:{value}%'></div></div>"

def prog_row(label, value):
    return (f"<div class='prog'><div class='prog-head'><span>{label}</span><b>{value}%</b></div>"
            f"{progress_bar(value)}</div>")

def stat_card(label, value, note, ic):
    return (f"<div class='card'><div class='stat-top'><div><div class='muted'>{label}</div>"
            f"<div class='stat-val'>{value}</div></div><div class='stat-ic'>{icon(ic)}</div></div>"
            f"<div class='muted sm'>{note}</div></div>")

def item(title, sub="", right="", ic=None, flat=False):
    box = f"<div class='ic-box'>{icon(ic)}</div>" if ic else ""
    cls = "item flat" if flat else "item"
    return (f"<div class='{cls}'><div class='left'>{box}<div><div class='t'>{title}</div>"
            f"<div class='s'>{sub}</div></div></div><div>{right}</div></div>")

def card(title, body, right="", right_muted=False):
    m = " m" if right_muted else ""
    r = f"<span class='card-right{m}'>{right}</span>" if right else ""
    return f"<div class='card'><div class='card-head'><h3>{title}</h3>{r}</div>{body}</div>"

def grid(cols, *items):
    return f"<div class='grid g{cols}'>{''.join(items)}</div>"

def line_chart_svg(values, labels, ymin=40, ymax=100):
    W, H, L, R, T, B = 600, 230, 38, 26, 12, 30
    n = len(values)
    xs = [L + i * (W - L - R) / (n - 1) for i in range(n)]
    y = lambda v: T + (ymax - v) / (ymax - ymin) * (H - T - B)
    grid_l = "".join(
        f'<line x1="{L}" x2="{W - R}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#e5e7ef"/>'
        f'<text x="{L - 8}" y="{y(t) + 4:.1f}" text-anchor="end" font-size="11" fill="#646b88">{t}</text>'
        for t in (40, 55, 70, 85, 100))
    pts = " ".join(f"{x:.1f},{y(v):.1f}" for x, v in zip(xs, values))
    area = f"{xs[0]:.1f},{y(ymin):.1f} {pts} {xs[-1]:.1f},{y(ymin):.1f}"
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y(v):.1f}" r="4.5" fill="{"#4f46e5" if i == n - 1 else "#fff"}" '
        f'stroke="#4f46e5" stroke-width="2"/>' for i, (x, v) in enumerate(zip(xs, values)))
    labs = "".join(
        f'<text x="{x:.1f}" y="{H - 8}" text-anchor="middle" font-size="11" fill="#646b88">{lb}</text>'
        for x, lb in zip(xs, labels))
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg">{grid_l}'
            f'<polygon points="{area}" fill="#4f46e5" fill-opacity="0.08"/>'
            f'<polyline points="{pts}" fill="none" stroke="#4f46e5" stroke-width="2"/>{dots}{labs}</svg>')

# ===== Halaman bersama =====
def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)

def profile_page(role_label):
    header("Profil", f"Akun {role_label}")
    with st.form("form_profil"):
        st.text_input("Nama lengkap", value="Nama Pengguna")
        st.text_input("Email", value="user@sekolah.id")
        st.text_input("No. HP", value="08123456789")
        if st.form_submit_button("Simpan", type="primary"):
            st.success("Profil berhasil disimpan.")

def rekomendasi_page():
    header("Rekomendasi", "Saran belajar berdasarkan perkembangan")
    for teks, mapel in get_rekomendasi():
        with st.container(border=True):
            st.markdown(f"**{mapel}**")
            st.write(teks)


def pastikan_backend_wajah(butuh_identitas=True):
    """Periksa kesiapan backend wajah; tampilkan panduan jelas & opsi uji kamera bila belum aktif."""
    from services.face_api import backend_siap, get_api_url, health_status, is_remote_configured

    info, err_msg = health_status()
    if backend_siap(info, butuh_identitas=butuh_identitas):
        return info

    api_url = get_api_url()
    if info and info.get("model_yolo11") == "siap" and info.get("database") == "terhubung":
        st.warning(
            f"Backend di `{api_url}` aktif, tetapi belum ada identitas wajah terdaftar di database. "
            "Daftarkan minimal satu wajah di menu Registrasi Wajah terlebih dahulu."
        )
    elif is_remote_configured():
        st.error(
            f"Layanan pengenalan wajah di `{api_url}` belum merespons. "
            "Jika memakai Hugging Face Spaces, server mungkin sedang bangun (cold start 15–60 detik) atau URL Secrets belum sesuai."
        )
    else:
        st.error(
            "Layanan pengenalan wajah belum aktif (`FACE_API_URL` masih mengarah ke `http://127.0.0.1:5000`).\n\n"
            "- **Jika dijalankan lokal:** jalankan `python api.py` dari folder `backend`.\n"
            "- **Jika di-deploy ke Streamlit Cloud:** backend di folder `backend/` **wajib ikut di-hosting terpisah** "
            "(mis. ke Hugging Face Spaces menggunakan `backend/Dockerfile`), lalu tambahkan "
            "`FACE_API_URL = \"https://<space-anda>.hf.space\"` di **App Settings → Secrets** Streamlit Cloud."
        )

    detail = (info or {}).get("error") or err_msg
    if detail:
        st.caption(f"Detail teknis: {detail}")

    if st.button("Hubungkan ulang ke backend", type="primary", key=f"retry_backend_{butuh_identitas}"):
        st.rerun()

    with st.expander("Uji kamera browser (tanpa backend)"):
        st.caption("Gunakan ini hanya untuk memastikan izin kamera di browser berjalan normal.")
        test_snap = st.camera_input("Pratinjau kamera", key=f"uji_cam_{butuh_identitas}")
        if test_snap is not None:
            st.success("Kamera browser berfungsi normal! Tinggal hubungkan backend untuk memproses foto.")

    st.stop()