
from src.models.deepfm import build_deepfm

categorical_features = [
    "student_id",
    "material_id",
    "subject",
    "topic",
    "material_type",
    "grade"
]

numerical_features = [
    "quiz_score_before",
    "attempts",
    "study_time_minutes"
]

vocab_sizes = {
    "student_id": 120,
    "material_id": 24,
    "subject": 5,
    "topic": 8,
    "material_type": 3,
    "grade": 6
}

model = build_deepfm(
    categorical_features,
    numerical_features,
    vocab_sizes
)

model.summary()

print("\nDeepFM berhasil dibuat!")
