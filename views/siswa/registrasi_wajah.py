from html import escape
import streamlit as st
from components.ui import header
from services.face_api import health, backend_siap, register

TARGET = 10   # jumlah foto yang disarankan
MINIMAL = 5   # batas minimal di halaman ini (backend sendiri meminta >= 3 foto valid)
MAKS = 30     # batas backend

header("Registrasi Wajah", "Daftarkan wajahmu supaya bisa absen otomatis")

# --- Status backend ---
info = health()
if not backend_siap(info, butuh_identitas=False):
    st.error(
        "Layanan pengenalan wajah belum aktif. "
        "Jalankan backend dari folder `backend` (`python api.py`), lalu muat ulang halaman."
    )
    if info and info.get("error"):
        st.caption(f"Detail: {info['error']}")
    st.stop()

st.session_state.setdefault("rw_foto", [])   # foto dari kamera
st.session_state.setdefault("rw_cam", 0)     # ganti key kamera agar kembali kosong setelah foto disimpan

# --- Data diri ---
with st.container(border=True):
    kiri, kanan = st.columns(2)
    nim = kiri.text_input("NIM", placeholder="Contoh: 064002300024", key="rw_nim")
    nama = kanan.text_input("Nama lengkap", placeholder="Nama sesuai data kampus", key="rw_nama")

# --- Foto wajah ---
st.markdown("**Foto wajah**")
st.caption(
    f"Kumpulkan sekitar {TARGET} foto dengan posisi berbeda: lurus, sedikit menoleh ke kiri dan kanan, "
    "sedikit menunduk dan mendongak. Pakai cahaya dari depan dan hanya satu wajah dalam foto."
)

tab_kamera, tab_unggah = st.tabs(["Ambil dari kamera", "Unggah foto"])

with tab_kamera:
    snap = st.camera_input("Ambil foto", key=f"rw_cam_{st.session_state.rw_cam}")
    if snap is not None:
        st.info("Foto ini belum tersimpan. Klik **Simpan foto ini** supaya ikut dihitung.")
        if st.button("Simpan foto ini", type="primary", key="rw_simpan"):
            st.session_state.rw_foto.append(snap.getvalue())
            st.session_state.rw_cam += 1
            st.rerun()

with tab_unggah:
    unggahan = st.file_uploader(
        "Pilih beberapa foto (JPG atau PNG)", type=["jpg", "jpeg", "png"],
        accept_multiple_files=True, key="rw_unggah",
    )

semua = list(st.session_state.rw_foto) + [f.getvalue() for f in (unggahan or [])]

# --- Ringkasan foto terkumpul ---
st.progress(min(len(semua) / TARGET, 1.0))
st.caption(f"{len(semua)} foto terkumpul (disarankan {TARGET}, minimal {MINIMAL}, maksimal {MAKS}).")
if semua:
    kolom = st.columns(6)
    for i, data in enumerate(semua[:12]):
        kolom[i % 6].image(data, alt=f"Pratinjau foto wajah ke-{i + 1}")
    if len(semua) > 12:
        st.caption(f"... dan {len(semua) - 12} foto lainnya.")
if st.session_state.rw_foto and st.button("Hapus foto dari kamera", key="rw_hapus"):
    st.session_state.rw_foto = []
    st.rerun()

# --- Kirim ---
perbarui = st.checkbox("Perbarui data wajah jika NIM ini sudah terdaftar", key="rw_perbarui")

if st.button("Daftarkan wajah", type="primary", width="stretch", key="rw_kirim"):
    nim_bersih, nama_bersih = nim.strip(), nama.strip()
    if not (nim_bersih.isdigit() and 5 <= len(nim_bersih) <= 20):
        st.error("NIM harus berupa angka (5-20 digit).")
    elif not nama_bersih:
        st.error("Nama lengkap wajib diisi.")
    elif len(semua) < MINIMAL:
        st.error(f"Kumpulkan minimal {MINIMAL} foto. Sekarang baru {len(semua)}.")
    elif len(semua) > MAKS:
        st.error(f"Maksimal {MAKS} foto. Sekarang {len(semua)}, hapus sebagian dulu.")
    else:
        with st.spinner("Memproses foto... (pendaftaran pertama bisa 1-2 menit)"):
            hasil = register(nim_bersih, nama_bersih, semua, perbarui)

        dilewati = hasil.get("foto_dilewati") or []
        if hasil.get("status") == "berhasil":
            st.success(
                f"Wajah {escape(str(hasil.get('nama', nama_bersih)))} berhasil "
                f"{'diperbarui' if hasil.get('diperbarui') else 'didaftarkan'} "
                f"dari {hasil.get('foto_valid', '?')} foto. Kamu sudah bisa absen di halaman Absensi."
            )
            st.session_state.rw_foto = []
            st.session_state.rw_cam += 1
            st.caption("Catatan: foto yang diunggah lewat tab Unggah tidak terhapus otomatis dari daftar.")
        else:
            st.error(hasil.get("pesan", "Registrasi gagal."))
        if dilewati:
            with st.expander(f"{len(dilewati)} foto dilewati"):
                for d in dilewati:
                    st.write(f"Foto ke-{d.get('urutan', '?')}: {d.get('alasan', '-')}")
