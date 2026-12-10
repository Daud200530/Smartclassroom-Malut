
import cv2
import os
from ultralytics import YOLO
from database import koneksi_database

# =====================================
# KONFIGURASI PROJECT
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_PATH = os.path.join(BASE_DIR, "yolov11n-face.pt")

os.makedirs(DATASET_DIR, exist_ok=True)

# Load model YOLO Face
model = YOLO(MODEL_PATH)


# =====================================
# REGISTRASI MAHASISWA
# =====================================

def registrasi_mahasiswa():

    nim = input("Masukkan NIM mahasiswa: ").strip()
    nama = input("Masukkan nama mahasiswa: ").strip()

    if not nim or not nama:
        print("NIM dan nama wajib diisi!")
        return

    # Cek mahasiswa di SQLite
    conn = koneksi_database()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT id FROM mahasiswa WHERE nim = ?",
            (nim,)
        )

        data = cursor.fetchone()

        if data:
            mahasiswa_id = data[0]
            print("\nMahasiswa sudah terdaftar!")
            print("Melanjutkan registrasi dataset...")

        else:
            cursor.execute(
                "INSERT INTO mahasiswa (nim, nama) VALUES (?, ?)",
                (nim, nama)
            )

            mahasiswa_id = cursor.lastrowid
            conn.commit()

            print("\nMahasiswa berhasil didaftarkan!")

    except Exception as e:
        print("Database error:", e)
        conn.close()
        return

    conn.close()

    # =================================
    # FOLDER DATASET
    # =================================

    folder_mahasiswa = os.path.join(DATASET_DIR, nim)
    os.makedirs(folder_mahasiswa, exist_ok=True)

    jumlah_foto = 0
    target_foto = 30

    # Hitung foto yang sudah ada di folder
    foto_lama = [
        f for f in os.listdir(folder_mahasiswa)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    jumlah_foto = len(foto_lama)

    if jumlah_foto >= target_foto:
        print("Dataset sudah mencapai 30 foto!")
        return

    # =================================
    # AKTIFKAN KAMERA
    # =================================

    kamera = cv2.VideoCapture(0)

    if not kamera.isOpened():
        print("Kamera tidak dapat dibuka!")
        return

    print("\nKAMERA AKTIF!")
    print("Hadapkan wajah ke kamera.")
    print("Klik jendela kamera agar aktif.")
    print("Tekan S untuk mengambil foto.")
    print("Tekan Q untuk membatalkan.")
    print(f"Foto saat ini: {jumlah_foto}/{target_foto}")

    try:

        while jumlah_foto < target_foto:

            berhasil, frame = kamera.read()

            if not berhasil:
                print("Gagal membaca kamera!")
                break

            frame_asli = frame.copy()

            # Deteksi wajah
            hasil = model.predict(
                frame,
                conf=0.5,
                verbose=False
            )

            wajah_crop = None
            wajah_terdeteksi = False

            if len(hasil) > 0 and len(hasil[0].boxes) > 0:

                boxes = hasil[0].boxes

                # Pilih wajah dengan confidence tertinggi
                index = int(boxes.conf.argmax().item())

                box = boxes.xyxy[index].cpu().numpy()
                x1, y1, x2, y2 = map(int, box)

                h, w = frame.shape[:2]

                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(w, x2)
                y2 = min(h, y2)

                wajah_crop = frame_asli[y1:y2, x1:x2]

                if wajah_crop.size > 0:
                    wajah_terdeteksi = True

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        "WAJAH TERDETEKSI",
                        (x1, max(25, y1 - 10)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

            # Tampilan informasi
            cv2.putText(
                frame,
                f"DATASET: {jumlah_foto}/{target_foto}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "S = FOTO | Q = KELUAR",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            if not wajah_terdeteksi:
                cv2.putText(
                    frame,
                    "WAJAH BELUM TERDETEKSI",
                    (20, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2
                )

            cv2.imshow("Registrasi Dataset Wajah", frame)

            # Membaca keyboard
            key = cv2.waitKey(10) & 0xFF

            # =================================
            # TOMBOL S UNTUK FOTO
            # =================================

            if key == ord('s') or key == ord('S'):

                if wajah_terdeteksi and wajah_crop is not None:

                    nomor_foto = jumlah_foto + 1

                    nama_file = f"wajah_{nomor_foto:03d}.jpg"

                    lokasi = os.path.join(
                        folder_mahasiswa,
                        nama_file
                    )

                    berhasil_simpan = cv2.imwrite(
                        lokasi,
                        wajah_crop
                    )

                    if berhasil_simpan:

                        try:
                            conn = koneksi_database()
                            cursor = conn.cursor()

                            cursor.execute("""
                                INSERT INTO dataset_wajah
                                (mahasiswa_id, lokasi_foto)
                                VALUES (?, ?)
                            """, (mahasiswa_id, lokasi))

                            conn.commit()
                            conn.close()

                            jumlah_foto += 1

                            print(
                                f"Foto {jumlah_foto}/{target_foto} "
                                "berhasil disimpan!"
                            )

                        except Exception as e:
                            conn.close()

                            if os.path.exists(lokasi):
                                os.remove(lokasi)

                            print("Gagal menyimpan ke SQLite:", e)

                    else:
                        print("Gagal menyimpan foto!")

                else:
                    print("Wajah belum terdeteksi! Coba lagi.")

            # =================================
            # TOMBOL Q UNTUK KELUAR
            # =================================

            elif key == ord('q') or key == ord('Q'):
                print("Registrasi dibatalkan.")
                break

    finally:

        kamera.release()
        cv2.destroyAllWindows()

    print("\n=================================")
    print("HASIL REGISTRASI DATASET")
    print("Nama:", nama)
    print("NIM:", nim)
    print(f"Jumlah foto: {jumlah_foto}/{target_foto}")
    print("=================================")


# =====================================
# PROGRAM UTAMA
# =====================================

if __name__ == "__main__":
    registrasi_mahasiswa()


