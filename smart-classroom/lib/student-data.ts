// Data contoh siswa (Emily Stone) & orang tuanya. Konsisten dengan data guru di lib/data.ts.
import type { Topic } from "./data";

export const me = { name: "Emily Stone", first: "Emily", grade: 11, nis: "2024-1187", email: "emily.stone@sekolah.sch.id", school: "SMA Learnly Demo" };
export const parent = { name: "Ibu Dewi Stone", first: "Ibu Dewi", email: "dewi.stone@email.com", phone: "0812-3456-7890", relation: "Ibu" };
export const TEACHER = "Pak Rudy";

export const myClassIds: string[] = ["bio", "calc", "lit", "chem"];
export const myClassProgress: Record<string, number> = { bio: 62, calc: 48, lit: 70, chem: 41 };

export type TopicStatus = "selesai" | "berjalan" | "belum";
export const classTopics: Record<string, { name: string; status: TopicStatus }[]> = {
  bio: [{ name: "Cell Division (Mitosis)", status: "selesai" }, { name: "Mendelian Crossing", status: "selesai" }, { name: "Punnett Square Probability", status: "berjalan" }, { name: "Genetic Transcription", status: "belum" }],
  calc: [{ name: "Integration by Parts", status: "selesai" }, { name: "Series Convergence", status: "berjalan" }, { name: "Taylor Series", status: "belum" }],
  lit: [{ name: "Poetry Analysis", status: "selesai" }, { name: "Narrative Voice", status: "selesai" }, { name: "Modernism", status: "belum" }],
  chem: [{ name: "Periodic Trends", status: "selesai" }, { name: "Stoichiometry", status: "berjalan" }, { name: "Acids and Bases", status: "belum" }],
};

export type Quiz = { id: string; title: string; classId: string; topic: string; date: string; correct: number; total: number };
export const quizzes: Quiz[] = [
  { id: "q1", title: "Kuis Punnett Square", classId: "bio", topic: "Punnett Square Probability", date: "2026-11-12", correct: 5, total: 10 },
  { id: "q2", title: "Kuis Stoikiometri", classId: "chem", topic: "Stoichiometry", date: "2026-11-10", correct: 6, total: 10 },
  { id: "q3", title: "Kuis Deret Konvergen", classId: "calc", topic: "Series Convergence", date: "2026-11-05", correct: 6, total: 10 },
  { id: "q4", title: "Kuis Sudut Pandang Naratif", classId: "lit", topic: "Narrative Voice", date: "2026-10-30", correct: 8, total: 10 },
  { id: "q5", title: "Kuis Hukum Mendel", classId: "bio", topic: "Mendelian Crossing", date: "2026-10-22", correct: 7, total: 10 },
  { id: "q6", title: "Kuis Integral Parsial", classId: "calc", topic: "Integration by Parts", date: "2026-10-15", correct: 8, total: 10 },
  { id: "q7", title: "Kuis Analisis Puisi", classId: "lit", topic: "Poetry Analysis", date: "2026-10-12", correct: 8, total: 10 },
  { id: "q8", title: "Kuis Tren Periodik", classId: "chem", topic: "Periodic Trends", date: "2026-10-09", correct: 9, total: 10 },
  { id: "q9", title: "Kuis Mitosis", classId: "bio", topic: "Cell Division (Mitosis)", date: "2026-10-02", correct: 9, total: 10 },
];
export const quizScore = (q: Quiz) => Math.round((q.correct / q.total) * 100);

export type MyTopic = Topic & { classId: string };
export const myTopics: MyTopic[] = quizzes.map((q) => ({ name: q.topic, score: quizScore(q), classId: q.classId }));
export const myAverage = Math.round(myTopics.reduce((s, t) => s + t.score, 0) / myTopics.length);
export const myWeeks = [62, 68, 71, myAverage];
export const overallProgress = Math.round(Object.values(myClassProgress).reduce((a, b) => a + b, 0) / myClassIds.length);

export const upcoming = [
  { id: "u1", title: "Kuis Genetic Transcription", classId: "bio", due: "Jumat, 20 Nov" },
  { id: "u2", title: "Kuis Taylor Series", classId: "calc", due: "Senin, 23 Nov" },
];

export type Rec = { id: string; type: string; title: string; reason: string; meta: string; href?: string };
export const studentRecs: Rec[] = [
  { id: "r1", type: "Latihan", title: "Latihan Punnett Square: peluang genotipe", reason: "Skor kuis Punnett Square 50%", meta: "AP Biology · 15 menit", href: "/siswa/belajar?materi=punnett" },
  { id: "r2", type: "Materi", title: "Ringkasan: Persilangan Monohibrid", reason: "Memperkuat dasar untuk topik Punnett Square", meta: "AP Biology · 10 menit", href: "/siswa/belajar?materi=punnett" },
  { id: "r3", type: "Latihan", title: "Soal stoikiometri: mol ke gram", reason: "Skor kuis Stoikiometri 60%", meta: "Chemistry 101 · 20 menit", href: "/siswa/belajar?materi=stoikiometri" },
  { id: "r4", type: "Materi", title: "Video: uji konvergensi deret", reason: "Skor kuis Deret Konvergen 60%", meta: "Calculus II · 12 menit", href: "/siswa/belajar" },
  { id: "r5", type: "Latihan", title: "Flashcard Mendelian Crossing", reason: "Skor kuis Hukum Mendel 70%", meta: "AP Biology · 8 menit", href: "/siswa/belajar?materi=punnett" },
];
export const parentRecs: Rec[] = [
  { id: "p1", type: "Latihan", title: "Dampingi 10 soal Punnett Square", reason: "Topik dengan skor terendah (50%). Cukup 15 menit, 2–3 kali seminggu.", meta: "AP Biology · 15 menit" },
  { id: "p2", type: "Aktivitas", title: "Diskusi: dari mana warna mata diwariskan?", reason: "Menghubungkan konsep genetika dengan contoh sehari-hari.", meta: "AP Biology · 10 menit" },
  { id: "p3", type: "Materi", title: "Tonton video stoikiometri bersama", reason: "Skor kuis Stoikiometri 60%. Minta Emily menjelaskan ulang langkahnya.", meta: "Chemistry 101 · 12 menit" },
  { id: "p4", type: "Aktivitas", title: "Hitung perbandingan bahan resep", reason: "Latihan konsep perbandingan mol lewat kegiatan memasak.", meta: "Chemistry 101 · 20 menit" },
  { id: "p5", type: "Latihan", title: "Kerjakan ulang kuis Deret Konvergen", reason: "Mengulang soal yang salah membantu pemahaman lebih cepat.", meta: "Calculus II · 20 menit" },
];

export const activities = [
  { id: "a1", date: "2026-11-17", text: "Membuka materi “Persilangan Monohibrid & Punnett Square”" },
  { id: "a2", date: "2026-11-16", text: "Menyelesaikan 12 flashcard Mendelian Crossing" },
  { id: "a3", date: "2026-11-12", text: "Mengerjakan Kuis Punnett Square (skor 50)" },
  { id: "a4", date: "2026-11-10", text: "Mengerjakan Kuis Stoikiometri (skor 60)" },
  { id: "a5", date: "2026-11-09", text: "Membaca ringkasan “Stoikiometri Dasar”" },
  { id: "a6", date: "2026-11-05", text: "Mengerjakan Kuis Deret Konvergen (skor 60)" },
];
