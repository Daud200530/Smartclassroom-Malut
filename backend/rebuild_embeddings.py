"""Bangun ulang dataset wajah bersih dan face_embeddings_sqlite.json.

Memperbaiki embedding yang sebelumnya tercemar kotak deteksi palsu (tembok/plafon)
dengan detektor YuNet/YOLOv11n-face + alignment mata sebelum Facenet512.

Jalankan dari folder backend:
    .\\venv\\Scripts\\python.exe rebuild_embeddings.py
"""
import json
import os
from pathlib import Path

import cv2
import numpy as np
from deepface import DeepFace

from api import (
    BASE_DIR,
    EMBEDDING_PATH,
    MODEL_NAME,
    ekstrak_wajah_dan_embedding,
    model_error,
    model_ready,
)
from database import koneksi_database

RAW_WAJAH_DIR = BASE_DIR.parent / "data" / "wajah"

# NIM yang fotonya di SQLite merupakan thumbnail wajah yang sudah terpotong ketat
PRE_CROPPED_NIMS = {
    "12345678910",   # pak abdul
    "064002300023",  # FARHAN IQBAL M
    "064002300036",  # RAFAEL GANTENG
    "064102600022",  # ahmad fairuz
    "064002200041",  # dimas
}


def embed_thumbnail_terpotong(frame):
    """Ekstrak embedding dari thumbnail wajah terpotong (coba align dengan padding, fallback skip)."""
    pad = 80
    padded = cv2.copyMakeBorder(frame, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    emb, _, _ = ekstrak_wajah_dan_embedding(padded)
    if emb is not None:
        return emb

    # Untuk sudut sangat miring (side profile) yang tidak terdeteksi oleh detektor frontal
    reps = DeepFace.represent(
        img_path=frame,
        model_name=MODEL_NAME,
        detector_backend="skip",
        enforce_detection=False,
        align=False,
    )
    vec = np.array(reps[0]["embedding"], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return (vec / norm) if norm > 0 else None


def filter_konsisten(embeddings, items, max_dist=0.45):
    """Buang outlier jauh jika setelah penyaringan masih tersisa cukup foto."""
    if len(embeddings) < 4:
        return embeddings, items
    rata0 = np.mean(np.stack(embeddings), axis=0)
    norm0 = np.linalg.norm(rata0)
    if norm0 == 0:
        return embeddings, items
    rata0 = rata0 / norm0
    kept = [
        (e, it)
        for e, it in zip(embeddings, items)
        if (1.0 - float(np.clip(np.dot(e, rata0), -1.0, 1.0))) <= max_dist
    ]
    if len(kept) >= max(2, len(embeddings) // 3):
        return [k[0] for k in kept], [k[1] for k in kept]
    return embeddings, items


def rebuild():
    if not model_ready:
        raise RuntimeError(f"Model deteksi/pengenalan belum siap: {model_error}")
    conn = koneksi_database()
    try:
        students = conn.execute(
            "SELECT id, nim, nama FROM mahasiswa ORDER BY id"
        ).fetchall()

        new_json = {}

        for mhs_id, nim, nama in students:
            raw_folder = RAW_WAJAH_DIR / nim
            embeddings = []
            clean_blobs = []
            source_mode = ""

            if raw_folder.is_dir() and list(raw_folder.glob("*.jpg")):
                source_mode = f"data/wajah/{nim}"
                for p in sorted(raw_folder.glob("*.jpg")):
                    frame = cv2.imread(str(p))
                    if frame is None:
                        continue
                    emb, face_crop, _ = ekstrak_wajah_dan_embedding(frame)
                    if emb is None:
                        continue
                    ok, jpg = cv2.imencode(".jpg", face_crop)
                    if ok:
                        embeddings.append(emb)
                        clean_blobs.append(jpg.tobytes())

                embeddings, clean_blobs = filter_konsisten(embeddings, clean_blobs)
                if clean_blobs:
                    conn.execute("DELETE FROM dataset_wajah WHERE mahasiswa_id = ?", (mhs_id,))
                    for i, jpg in enumerate(clean_blobs, start=1):
                        conn.execute(
                            "INSERT INTO dataset_wajah (mahasiswa_id, lokasi_foto, data_foto) VALUES (?, ?, ?)",
                            (mhs_id, f"registrasi/{nim}/{i:02d}.jpg", jpg),
                        )

            elif nim in PRE_CROPPED_NIMS:
                source_mode = "sqlite (pre-cropped)"
                rows = conn.execute(
                    "SELECT data_foto FROM dataset_wajah WHERE mahasiswa_id = ? ORDER BY id",
                    (mhs_id,),
                ).fetchall()
                for (blob,) in rows:
                    if not blob:
                        continue
                    frame = cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_COLOR)
                    if frame is None:
                        continue
                    emb = embed_thumbnail_terpotong(frame)
                    if emb is not None:
                        embeddings.append(emb)

            else:
                source_mode = "sqlite (re-detect & clean)"
                rows = conn.execute(
                    "SELECT data_foto FROM dataset_wajah WHERE mahasiswa_id = ? ORDER BY id",
                    (mhs_id,),
                ).fetchall()
                for (blob,) in rows:
                    if not blob:
                        continue
                    frame = cv2.imdecode(np.frombuffer(blob, np.uint8), cv2.IMREAD_COLOR)
                    if frame is None:
                        continue
                    emb, face_crop, _ = ekstrak_wajah_dan_embedding(frame)
                    if emb is None:
                        continue
                    ok, jpg = cv2.imencode(".jpg", face_crop)
                    if ok:
                        embeddings.append(emb)
                        clean_blobs.append(jpg.tobytes())

                embeddings, clean_blobs = filter_konsisten(embeddings, clean_blobs)
                if clean_blobs:
                    conn.execute("DELETE FROM dataset_wajah WHERE mahasiswa_id = ?", (mhs_id,))
                    for i, jpg in enumerate(clean_blobs, start=1):
                        conn.execute(
                            "INSERT INTO dataset_wajah (mahasiswa_id, lokasi_foto, data_foto) VALUES (?, ?, ?)",
                            (mhs_id, f"registrasi/{nim}/{i:02d}.jpg", jpg),
                        )

            if not embeddings:
                print(f"[PERINGATAN] {nim} ({nama}) -> 0 wajah valid ({source_mode})")
                continue

            rata = np.mean(np.stack(embeddings), axis=0)
            rata = (rata / np.linalg.norm(rata)).astype(np.float32)

            new_json[nim] = {
                "nama": nama,
                "embedding": rata.tolist(),
                "jumlah_foto": len(embeddings),
            }
            print(f"[OK] {nim:<13} {nama:<30} valid={len(embeddings):<3} sumber={source_mode}")

        conn.commit()
    finally:
        conn.close()

    EMBEDDING_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = EMBEDDING_PATH.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(new_json, f, ensure_ascii=False)
    os.replace(tmp, EMBEDDING_PATH)

    print("\n=== JARAK KOSINUS ANTAR IDENTITAS (HARUS > 0.40) ===")
    nims = list(new_json.keys())
    vecs = {k: np.array(v["embedding"], dtype=np.float32) for k, v in new_json.items()}
    min_dist = 999.0
    for i in range(len(nims)):
        for j in range(i + 1, len(nims)):
            a, b = nims[i], nims[j]
            dist = 1.0 - float(np.clip(np.dot(vecs[a], vecs[b]), -1.0, 1.0))
            min_dist = min(min_dist, dist)
            flag = " <-- BAHAYA" if dist <= 0.40 else ""
            print(f"  {a} ({new_json[a]['nama']}) <-> {b} ({new_json[b]['nama']}): {dist:.4f}{flag}")
    print(f"\nJarak minimum antar dua identitas berbeda: {min_dist:.4f}")


if __name__ == "__main__":
    rebuild()
