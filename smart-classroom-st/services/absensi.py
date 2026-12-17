import json
from datetime import datetime
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "data" / "absensi.json"
STATUS = ["Hadir", "Izin", "Sakit", "Alpha"]
CHILD_ID = "s3"  # Emily Stone (anak dari akun orang tua)

ROSTER = {
    "bio": [
        {"id": "s3", "name": "Emily Stone", "face": True},
        {"id": "s7", "name": "Dimas Prakoso", "face": True},
        {"id": "s8", "name": "Putri Ayu", "face": False},
        {"id": "s1", "name": "John Davis", "face": False},
        {"id": "s5", "name": "Carlos Vance", "face": True},
        {"id": "s2", "name": "Maya Putri", "face": True},
        {"id": "s4", "name": "Rafi Pratama", "face": True},
        {"id": "s6", "name": "Nadia Salsabila", "face": True},
    ],
}

def _load():
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _save(data):
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def get_day(class_id, tgl):
    return _load().get(tgl, {}).get(class_id, {})

def set_status(class_id, tgl, sid, status):
    data = _load()
    rec = data.setdefault(tgl, {}).setdefault(class_id, {})
    if status is None:
        rec.pop(sid, None)
    else:
        rec[sid] = {"s": status, "t": datetime.now().strftime("%H:%M")}
    _save(data)

def mark_all(class_id, tgl, status="Hadir"):
    for s in ROSTER.get(class_id, []):
        set_status(class_id, tgl, s["id"], status)

def child_records(sid=CHILD_ID):
    """Semua catatan absensi satu siswa: [(tanggal, kelas, status, jam)], terbaru dulu."""
    out = []
    for tgl, kelas_map in _load().items():
        for kelas, rec in kelas_map.items():
            if sid in rec:
                out.append((tgl, kelas, rec[sid]["s"], rec[sid]["t"]))
    return sorted(out, reverse=True)