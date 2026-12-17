import streamlit as st
from components.ui import inject_css
from services.auth import authenticate_user, register_user

st.set_page_config(page_title="Learnly", layout="wide", initial_sidebar_state="expanded")
inject_css()

if "role" not in st.session_state:
    st.session_state.role = None

# Menu dan pengguna mengikuti Shell.tsx
CONFIG = {
    "guru": {
        "user": ("Pak Rudy", "Guru", "RD"),
        "nav": [
            ("views/guru/beranda.py", "Beranda", ":material/home:"),
            ("views/guru/kelas.py", "Kelas", ":material/groups:"),
            ("views/guru/materi.py", "Materi", ":material/description:"),
            ("views/guru/absensi.py", "Absensi", ":material/face:"),
            ("views/guru/validasi_wajah.py", "Validasi Wajah", ":material/verified_user:"),
            ("views/guru/kuis.py", "Kuis", ":material/quiz:"),
            ("views/guru/monitoring.py", "Monitoring", ":material/trending_up:"),
        ],
    },
    "siswa": {
        "user": ("Emily Stone", "Siswa · Kelas 11", "ES"),
        "nav": [
            ("views/siswa/beranda.py", "Beranda", ":material/home:"),
            ("views/siswa/kelas.py", "Kelas Saya", ":material/school:"),
            ("views/siswa/belajar.py", "Pusat Belajar", ":material/menu_book:"),
            ("views/siswa/progres.py", "Progres Saya", ":material/trending_up:"),
            ("views/siswa/kuis.py", "Kuis", ":material/quiz:"),
            ("views/siswa/absensi.py", "Absensi", ":material/event_available:"),
            ("views/siswa/registrasi_wajah.py", "Registrasi Wajah", ":material/face_retouching_natural:"),
            ("views/siswa/rekomendasi.py", "Rekomendasi", ":material/auto_awesome:"),
            ("views/siswa/umpan_balik.py", "Umpan Balik", ":material/chat:"),
            ("views/siswa/profil.py", "Profil", ":material/person:"),
        ],
    },
    "orang-tua": {
        "user": ("Ibu Dewi Stone", "Orang tua", "DS"),
        "nav": [
            ("views/orang_tua/beranda.py", "Beranda", ":material/home:"),
            ("views/orang_tua/perkembangan.py", "Perkembangan Anak", ":material/trending_up:"),
            ("views/orang_tua/kuis.py", "Hasil Kuis", ":material/fact_check:"),
            ("views/orang_tua/absensi.py", "Absensi", ":material/event_available:"),
            ("views/orang_tua/wawasan.py", "Wawasan Belajar", ":material/lightbulb:"),
            ("views/orang_tua/rekomendasi.py", "Rekomendasi", ":material/auto_awesome:"),
            ("views/orang_tua/profil.py", "Profil", ":material/person:"),
        ],
    },
}

LOGIN_CSS = (
    "<style>"
    ".stApp{background:radial-gradient(circle at 15% 20%,#2b3585 0%,#1c2563 35%,#111845 75%);}"
    "[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']{display:none;}"
    "header[data-testid='stHeader']{background:transparent;}"
    ".block-container{padding-top:9vh;max-width:1100px;}"
    ".lp{color:#fff;padding-right:24px;}"
    ".lp-logo{font-size:40px;font-weight:600;letter-spacing:-0.02em;margin-bottom:28px;}"
    ".lp-head{font-size:48px;font-weight:600;line-height:1.15;letter-spacing:-0.02em;margin-bottom:16px;}"
    ".lp-sub{font-size:18px;color:rgba(255,255,255,.72);max-width:430px;}"
    ".lp-foot{margin-top:48px;font-size:13px;color:rgba(255,255,255,.45);}"
    ".st-key-loginkart{background:#fff;border-radius:20px;padding:34px 34px 26px;"
    "box-shadow:0 24px 60px rgba(0,0,0,.35);}"
    ".kart-title{font-size:27px;font-weight:600;color:#151a3a;line-height:1.2;}"
    ".kart-sub{font-size:15px;color:#646b88;margin:4px 0 14px;}"
    ".st-key-loginkart label,.st-key-loginkart [data-testid='stWidgetLabel'] p{color:#151a3a !important;}"
    ".st-key-loginkart button[role='tab'] p{color:#151a3a !important;}"
    ".st-key-loginkart button[kind='primaryFormSubmit'] p,"
    ".st-key-loginkart button[kind='primary'] p{color:#fff !important;}"
    ".st-key-loginkart button[kind='primaryFormSubmit']{height:48px;font-size:16px;}"
    ".st-key-loginkart input{color:#151a3a;}"
    "</style>"
)

def login_page():
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    kiri, kanan = st.columns([1.15, 1], gap="large", vertical_alignment="center")

    with kiri:
        st.markdown(
            "<div class='lp'><div class='lp-logo'>Learnly</div>"
            "<div class='lp-head'>Belajar lebih terarah,<br>setiap hari.</div>"
            "<div class='lp-sub'>Platform kelas pintar untuk guru, siswa, dan orang tua.</div>"
            "<div class='lp-foot'>© 2026 Learnly</div></div>",
            unsafe_allow_html=True,
        )

    with kanan:
        with st.container(key="loginkart"):
            st.markdown(
                "<div class='kart-title'>Selamat datang</div>"
                "<div class='kart-sub'>Masuk untuk melanjutkan belajar.</div>",
                unsafe_allow_html=True,
            )
            tab_login, tab_register = st.tabs(["Masuk", "Daftar"])

            with tab_login:
                with st.form("form_login", border=False):
                    role = st.segmented_control(
                        "Masuk sebagai", list(CONFIG.keys()), default="guru",
                        format_func=lambda r: r.replace("-", " ").title(),
                        key="login_role",
                    )
                    st.text_input("Username", placeholder="Masukkan username", key="login_user")
                    st.text_input("Password", type="password",
                                  placeholder="Masukkan password", key="login_pwd")
                    masuk = st.form_submit_button("Masuk", type="primary", width="stretch")
                if masuk:
                    ok, res = authenticate_user(
                        st.session_state.get("login_user", ""),
                        st.session_state.get("login_pwd", ""),
                        role or "guru",
                    )
                    if ok:
                        st.session_state.role = res["role"]
                        st.session_state.user = res
                        st.rerun()
                    else:
                        st.error(res)

            with tab_register:
                with st.form("form_register", border=False):
                    st.selectbox("Daftar sebagai", list(CONFIG.keys()), key="reg_role",
                                 format_func=lambda r: r.replace("-", " ").title())
                    st.text_input("Nama lengkap", placeholder="Nama kamu", key="reg_nama")
                    st.text_input("Username", placeholder="Pilih username", key="reg_user")
                    st.text_input("Password", type="password",
                                  placeholder="Buat password", key="reg_pwd")
                    st.text_input("NIM Anak (khusus Orang Tua)",
                                  placeholder="Contoh: 064002300024", key="reg_anak_nim")
                    daftar = st.form_submit_button("Buat akun", type="primary", width="stretch")
                if daftar:
                    ok, msg = register_user(
                        st.session_state.get("reg_user", ""),
                        st.session_state.get("reg_pwd", ""),
                        st.session_state.get("reg_nama", ""),
                        st.session_state.get("reg_role", "siswa"),
                        st.session_state.get("reg_anak_nim", ""),
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

def logout():
    st.session_state.role = None
    st.session_state.pop("user", None)
    st.rerun()

if st.session_state.role is None:
    st.navigation([st.Page(login_page, title="Masuk")], position="hidden").run()
else:
    cfg = CONFIG[st.session_state.role]
    pages = [
        st.Page(path, title=title, icon=icon_, default=(i == 0))
        for i, (path, title, icon_) in enumerate(cfg["nav"])
    ]
    pg = st.navigation(pages)

    user_info = st.session_state.get("user")
    if user_info:
        nama = user_info["nama"]
        label = user_info["role"].replace("-", " ").title()
        inisial = user_info["inisial"]
    else:
        nama, label, inisial = cfg["user"]
    with st.sidebar:
        st.markdown(
            f"""<div style="display:flex;align-items:center;gap:12px;background:rgba(255,255,255,.08);
            padding:12px;border-radius:10px;margin-top:8px">
            <div style="width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.15);
            display:flex;align-items:center;justify-content:center;font-weight:500;font-size:14px">{inisial}</div>
            <div style="line-height:1.2"><div style="font-size:14px;font-weight:500">{nama}</div>
            <div style="font-size:12px;opacity:.6">{label}</div></div></div>""",
            unsafe_allow_html=True,
        )
        st.button("Keluar", on_click=logout, width="stretch")

    pg.run()