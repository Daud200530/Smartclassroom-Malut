---
title: Smart Classroom Face API
emoji: 🎓
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 7860
---

# Smart Classroom Face Attendance API

Backend pengenalan wajah (YuNet + YOLOv11n-face + DeepFace Facenet512) untuk aplikasi Learnly / Smart Classroom.

Setelah deploy ke Hugging Face Spaces, salin URL Space (mis. `https://<username>-<space>.hf.space`) ke **App Settings → Secrets** di Streamlit Cloud sebagai:

```toml
FACE_API_URL = "https://<username>-<space>.hf.space"
```
