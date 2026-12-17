"use client";

import { useEffect, useState } from "react";
import {
  getDemoStudentById,
  type DemoStudent,
} from "@/lib/learnly-demo";

const API_URL =
  process.env.NEXT_PUBLIC_LEARNLY_API_URL || "http://127.0.0.1:8000";

const TOP_K = 5;

type Recommendation = {
  material_id: string;
  subject: string;
  topic: string;
  grade_range: string;
  material_type: string;
  difficulty: string;
  recommendation_score: number;
  reason: string;
};

type ApiResponse = {
  success: boolean;
  data_source: string;
  student_id: string;
  class_id: string;
  quiz_id: string;
  subject: string;
  topic: string;
  student_score: number;
  class_average: number;
  class_participant_count: number;
  remedial_required: boolean;
  status: string;
  profile: {
    student_id: string;
    grade: number;
    average_score: number;
    candidate_count: number;
    allowed_difficulty: string[];
    preferred_type: string;
  } | null;
  recommendations: Recommendation[];
};

export default function DeepFMRecommendations() {
  const [data, setData] = useState<ApiResponse | null>(null);
  const [student, setStudent] = useState<DemoStudent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function loadRecommendations() {
      setLoading(true);
      setError("");

      try {
        const studentId = sessionStorage.getItem("learnly_student_id");

        if (!studentId) {
          throw new Error("Akun siswa belum ditemukan. Silakan login kembali menggunakan NIM.");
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

        const result = await response.json();

        if (!response.ok) {
          throw new Error(
            result.detail || "Gagal mengambil hasil evaluasi remedial."
          );
        }

        if (!result.success || !Array.isArray(result.recommendations)) {
          throw new Error("Format respons API tidak sesuai.");
        }

        if (!cancelled) {
          setStudent(currentStudent);
          setData(result as ApiResponse);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Tidak dapat terhubung ke server Learnly."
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
  }, [retry]);

  if (loading) {
    return (
      <div className="rounded-xl border p-6">
        Memuat hasil evaluasi dan rekomendasi DeepFM...
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border p-6">
        <p className="font-semibold text-red-600">
          Gagal memuat rekomendasi
        </p>
        <p className="mt-2 text-sm">{error}</p>
        <button
          onClick={() => setRetry((value) => value + 1)}
          className="mt-4 rounded-lg border px-4 py-2"
        >
          Coba lagi
        </button>
      </div>
    );
  }

  if (!data || !student) return null;

  return (
    <div className="space-y-6">
      <section className="rounded-xl border p-5">
        <h2 className="text-lg font-semibold">{student.name}</h2>
        <p className="mt-1 text-sm text-gray-500">
          NIM {student.nim} · Kelas {student.grade} SD
        </p>
      </section>

      {/* HASIL EVALUASI KUIS */}
      <section className="rounded-xl border p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold">
              Hasil Evaluasi Kuis
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              {data.subject} — {data.topic}
            </p>
          </div>

          <span
            className={`rounded-lg px-3 py-1 text-sm font-semibold ${
              data.remedial_required
                ? "bg-red-100 text-red-700"
                : "bg-green-100 text-green-700"
            }`}
          >
            {data.status.replaceAll("_", " ")}
          </span>
        </div>

        <div className="mt-5 grid grid-cols-2 gap-4 md:grid-cols-3">
          <div>
            <p className="text-sm text-gray-500">Nilai Siswa</p>
            <p className="mt-1 text-2xl font-bold">
              {data.student_score.toFixed(2)}
            </p>
          </div>

          <div>
            <p className="text-sm text-gray-500">Rata-rata Kelas</p>
            <p className="mt-1 text-2xl font-bold">
              {data.class_average.toFixed(2)}
            </p>
          </div>

          <div>
            <p className="text-sm text-gray-500">Peserta Kuis</p>
            <p className="mt-1 text-2xl font-bold">
              {data.class_participant_count}
            </p>
          </div>
        </div>

        <div className="mt-5 rounded-lg bg-gray-50 p-4">
          {data.remedial_required ? (
            <p className="text-sm text-gray-700">
              Nilai kamu berada di bawah rata-rata kelas.
              Sistem merekomendasikan materi tambahan pada topik{" "}
              <strong>{data.topic}</strong> untuk membantu meningkatkan pemahaman.
            </p>
          ) : (
            <p className="text-sm text-gray-700">
              Nilai kamu sudah mencapai atau melampaui rata-rata kelas.
              Saat ini tidak diperlukan rekomendasi remedial.
            </p>
          )}
        </div>
      </section>

      {/* PROFIL BELAJAR */}
      {data.profile && (
        <section className="rounded-xl border p-5">
          <h2 className="text-lg font-semibold">Profil Belajar</h2>

          <div className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-3">
            <div>
              <p className="text-sm text-gray-500">Kelas</p>
              <p className="font-semibold">{data.profile.grade} SD</p>
            </div>

            <div>
              <p className="text-sm text-gray-500">
                Rata-rata Diagnostik
              </p>
              <p className="font-semibold">
                {data.profile.average_score.toFixed(2)}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500">Preferensi Materi</p>
              <p className="font-semibold">
                {data.profile.preferred_type}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500">
                Prioritas Kesulitan
              </p>
              <p className="font-semibold">
                {data.profile.allowed_difficulty.join(", ")}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500">Jumlah Kandidat</p>
              <p className="font-semibold">
                {data.profile.candidate_count}
              </p>
            </div>
          </div>
        </section>
      )}

      {/* REKOMENDASI DEEPFM */}
      {data.remedial_required && (
        <section>
          <h2 className="mb-2 text-lg font-semibold">
            Rekomendasi Materi dari DeepFM
          </h2>

          <p className="mb-4 text-sm text-gray-500">
            Materi diurutkan berdasarkan skor prediksi rekomendasi
            DeepFM dan disesuaikan dengan topik kuis.
          </p>

          {data.recommendations.length === 0 ? (
            <div className="rounded-xl border p-5 text-sm text-gray-500">
              Belum tersedia materi rekomendasi untuk topik ini.
            </div>
          ) : (
            <div className="space-y-4">
              {data.recommendations.map((item, index) => (
                <article
                  key={item.material_id}
                  className="rounded-xl border p-5"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <p className="text-sm text-gray-500">
                        Rekomendasi #{index + 1} · {item.material_id}
                      </p>

                      <h3 className="mt-1 font-semibold">
                        {item.subject} — {item.topic}
                      </h3>
                    </div>

                    <span className="rounded-lg bg-gray-100 px-3 py-1 text-sm">
                      {item.difficulty}
                    </span>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-2 text-sm">
                    <span className="rounded-md border px-2 py-1">
                      {item.material_type}
                    </span>

                    <span className="rounded-md border px-2 py-1">
                      {item.grade_range}
                    </span>

                    <span className="rounded-md border px-2 py-1">
                      Skor DeepFM: {item.recommendation_score.toFixed(4)}
                    </span>
                  </div>

                  <p className="mt-3 text-sm text-gray-600">
                    {item.reason}
                  </p>

                  <p className="mt-4 text-sm text-gray-400">
                    Konten materi belum tersedia di halaman belajar.
                  </p>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      <p className="text-xs text-gray-400">
        Sumber data: {data.data_source} · ID Kuis: {data.quiz_id}
      </p>

      <button
        onClick={() => setRetry((value) => value + 1)}
        className="rounded-lg border px-4 py-2 text-sm transition hover:bg-gray-50"
      >
        Perbarui hasil
      </button>
    </div>
  );
}
