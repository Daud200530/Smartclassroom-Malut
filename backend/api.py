
from flask import Flask, jsonify
from ultralytics import YOLO
from pathlib import Path

app = Flask(__name__)

# Lokasi model YOLO11 khusus wajah
MODEL_PATH = Path(__file__).parent / "yolov11n-face.pt"

# Memuat model saat backend dimulai
model = None
model_error = None

try:
    model = YOLO(str(MODEL_PATH))
    print("Model YOLO11 wajah berhasil dimuat.")
except Exception as error:
    model_error = str(error)
    print("Model gagal dimuat:", model_error)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "aplikasi": "Smart Classroom Face Attendance API",
        "status": "aktif",
        "pesan": "Backend berhasil dijalankan"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "backend": "aktif",
        "model_yolo11": "siap" if model is not None else "gagal",
        "pengenalan_identitas": "belum diimplementasikan",
        "database": "belum dihubungkan"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
