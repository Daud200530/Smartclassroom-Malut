# Learnly DeepFM — Tahap 1

Proyek capstone untuk prototipe rekomendasi materi belajar siswa SD menggunakan DeepFM.

## Isi dataset awal

- `data/raw/materials.csv`: katalog 24 materi (8 topik × 3 jenis materi).
- `data/raw/interactions.csv`: interaksi simulasi dari 120 siswa; materi hanya diberikan kepada kelas yang sesuai dengan `grade_range`.

Dataset dibuat secara sintetis dan **bukan data siswa sungguhan**. Nilai, durasi, percobaan, penyelesaian, dan label adalah data simulasi untuk menguji pipeline awal.

## Definisi target eksperimen

`label = 1` jika `learning_gain >= 8` dan `completion_rate >= 0.70`; selain itu `label = 0`.

Untuk pelatihan model, fitur input awal yang disarankan:
- Kategorikal: `student_id`, `material_id`, `subject`, `topic`, `material_type`, `grade`
- Numerik: `quiz_score_before`, `attempts`, `study_time_minutes`, `completion_rate`
- Target: `label`

Jangan masukkan `quiz_score_after` atau `learning_gain` sebagai fitur input karena keduanya digunakan untuk membentuk target. Itu akan menyebabkan data leakage.

## Menjalankan generator

Dari terminal VS Code, pastikan berada di folder `learnly-deepfm`, lalu jalankan:

```bash
python3 src/data/generate_dataset.py
```

Script hanya memakai standard library Python.

## Setup environment Mac

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jika memakai Mac Apple Silicon, instalasi TensorFlow dapat bergantung pada versi Python dan dukungan wheel yang tersedia. Untuk tahap dataset, TensorFlow belum diperlukan.

## Tahapan berikutnya

1. Validasi dataset dan distribusi label.
2. Preprocessing kategorikal dan numerik.
3. Membuat split train/validation/test tanpa mencampur interaksi siswa secara sembarangan.
4. Implementasi FM + DNN (DeepFM).
5. Training dan evaluasi ranking rekomendasi.
