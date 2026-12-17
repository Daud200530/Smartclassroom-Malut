"use client";

import { useEffect, useState } from "react";
import {
  getDemoStudentById,
  type DemoStudent,
} from "@/lib/learnly-demo";

const API_URL =
  process.env.NEXT_PUBLIC_LEARNLY_API_URL ?? "http://127.0.0.1:8000";

const TOP_K = 3;

type Recommendation = {
  material_id: string;
  subject: string;
  topic: string;
  difficulty: string;
  material_type: string;
  recommendation_score: number;
  reason: string;
};

type ApiResponse = {
  success: boolean;
  remedial_required: boolean;
  recommendations: Recommendation[];
  detail?: string;
};

export default function DeepFMRecommendationPreview() {
  const [items, setItems] = useState<Recommendation[]>([]);
  const [remedialRequired, setRemedialRequired] = useState(false);
  const [student, setStudent] = useState<DemoStudent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadRecommendations() {
      try {
        setLoading(true);
        setError("");

        const studentId = sessionStorage.getItem("learnly_student_id");

        if (!studentId) {
          throw new Error("Akun siswa belum ditemukan. Silakan login kembali.");
        }

        const currentStudent = getDemoStudentById(studentId);

        if (!currentStudent) {
          throw new Error("Data akun siswa tidak ditemukan. Silakan login kembali.");
        }

        const response = await fetch(
          `${API_URL}/remedial-recommendations`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              student_id: currentStudent.studentId,
              quiz_id: currentStudent.quizId,
              top_k: TOP_K,
            }),
          }
        );

        const result: ApiResponse = await response.json();

        if (!response.ok || !result.success) {
          throw new Error(
            result.detail || "Gagal mengambil rekomendasi DeepFM."
          );
        }

        if (!cancelled) {
          setStudent(currentStudent);
          setItems(result.recommendations ?? []);
          setRemedialRequired(result.remedial_required);
        }
      } catch (err: unknown) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Server Learnly tidak dapat dihubungi."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadRecommendations();

    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <p className="text-sm text-muted">
        Memuat rekomendasi dari DeepFM...
      </p>
    );
  }

  if (error) {
    return (
      <p className="text-sm text-red-600">
        Rekomendasi AI belum tersedia: {error}
      </p>
    );
  }

  if (!student) return null;

  if (!remedialRequired) {
    return (
      <p className="text-sm text-muted">
        {student.name}, nilai kamu sudah mencapai rata-rata kelas.
        Saat ini tidak diperlukan rekomendasi remedial.
      </p>
    );
  }

  if (items.length === 0) {
    return (
      <p className="text-sm text-muted">
        Belum ada rekomendasi untuk siswa ini.
      </p>
    );
  }

  return (
    <div>
      <p className="mb-3 text-xs text-muted">
        Rekomendasi untuk {student.name} · Kelas {student.grade} SD
      </p>

      <ul className="space-y-2">
        {items.map((item, index) => (
          <li
            key={item.material_id}
            className="rounded-lg bg-canvas px-3.5 py-3"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <p className="text-xs text-muted">
                  Rekomendasi #{index + 1} · {item.material_id}
                </p>

                <p className="text-sm font-medium">
                  {item.subject} — {item.topic}
                </p>
              </div>

              <span className="text-xs">{item.difficulty}</span>
            </div>

            <p className="mt-2 text-xs text-muted">
              {item.material_type} · Skor DeepFM:{" "}
              {item.recommendation_score.toFixed(4)}
            </p>

            <p className="mt-1 text-xs text-muted">{item.reason}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
