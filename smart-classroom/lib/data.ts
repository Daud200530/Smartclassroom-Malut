// Data contoh. Ganti dengan query MySQL (mis. lewat Prisma/Drizzle) saat backend siap.

export type Risk = "high" | "medium" | "low";
export type Subject = "Sains" | "Matematika" | "Ilmu Sosial" | "Bahasa";
export const subjects: Subject[] = ["Sains", "Matematika", "Ilmu Sosial", "Bahasa"];

export type ClassItem = {
  id: string; name: string; grade: number; code: string; subject: Subject;
  students: number; next: string; progress: number; lastActive: number; // 0 = paling baru
};

export const classes: ClassItem[] = [
  { id: "bio", name: "AP Biology", grade: 11, code: "AP-BIOL", subject: "Sains", students: 28, next: "Besok, 09.00", progress: 68, lastActive: 0 },
  { id: "calc", name: "Calculus II", grade: 12, code: "MATH-CALC", subject: "Matematika", students: 24, next: "Hari ini, 13.30", progress: 45, lastActive: 1 },
  { id: "hist", name: "World History", grade: 10, code: "HIST-WLD", subject: "Ilmu Sosial", students: 31, next: "Kamis, 10.00", progress: 80, lastActive: 3 },
  { id: "lit", name: "English Literature", grade: 11, code: "ENGL-LIT", subject: "Bahasa", students: 25, next: "Jumat, 11.00", progress: 55, lastActive: 4 },
  { id: "chem", name: "Chemistry 101", grade: 10, code: "CHEM-FND", subject: "Sains", students: 20, next: "Rabu, 11.30", progress: 40, lastActive: 2 },
  { id: "phys", name: "Physics", grade: 12, code: "PHYS-ADV", subject: "Sains", students: 18, next: "Hari ini, 14.00", progress: 92, lastActive: 5 },
];

export type Topic = { name: string; score: number };
export const analytics: Record<string, { weeks: number[]; topics: Topic[] }> = {
  bio: { weeks: [62, 78, 70, 84], topics: [{ name: "Cell Division (Mitosis)", score: 92 }, { name: "Mendelian Crossing", score: 74 }, { name: "Genetic Transcription", score: 45 }] },
  calc: { weeks: [70, 72, 76, 79], topics: [{ name: "Integration by Parts", score: 81 }, { name: "Series Convergence", score: 58 }] },
  hist: { weeks: [75, 77, 80, 83], topics: [{ name: "Cold War Origins", score: 88 }, { name: "Industrial Revolution", score: 69 }] },
  lit: { weeks: [68, 71, 73, 74], topics: [{ name: "Poetry Analysis", score: 77 }, { name: "Narrative Voice", score: 64 }] },
  chem: { weeks: [60, 66, 69, 72], topics: [{ name: "Periodic Trends", score: 83 }, { name: "Stoichiometry", score: 52 }] },
  phys: { weeks: [80, 84, 87, 90], topics: [{ name: "Kinematics", score: 94 }, { name: "Rotational Motion", score: 78 }] },
};

export const weekLabels = ["Minggu 1", "Minggu 2", "Minggu 3", "Minggu 4"];

export function getAnalytics(classId: string) {
  if (classId !== "all" && analytics[classId]) {
    const a = analytics[classId];
    return { weeks: a.weeks, topics: [...a.topics].sort((x, y) => x.score - y.score) };
  }
  const all = Object.values(analytics);
  const weeks = weekLabels.map((_, i) => Math.round(all.reduce((s, a) => s + a.weeks[i], 0) / all.length));
  const topics = all.flatMap((a) => a.topics).sort((x, y) => x.score - y.score);
  return { weeks, topics };
}

export type Student = { id: string; name: string; classId: string; gap: string; risk: Risk };
export const students: Student[] = [
  { id: "s1", name: "John Davis", classId: "bio", gap: "Meiosis Phase II Steps", risk: "high" },
  { id: "s2", name: "Maya Putri", classId: "chem", gap: "Stoichiometry", risk: "high" },
  { id: "s3", name: "Emily Stone", classId: "bio", gap: "Punnett Square Probability", risk: "medium" },
  { id: "s4", name: "Rafi Pratama", classId: "calc", gap: "Series Convergence", risk: "medium" },
  { id: "s5", name: "Carlos Vance", classId: "bio", gap: "Transcription Enzymes", risk: "low" },
  { id: "s6", name: "Nadia Salsabila", classId: "lit", gap: "Narrative Voice", risk: "low" },
];
const riskOrder: Record<Risk, number> = { high: 0, medium: 1, low: 2 };
export const sortByRisk = (list: Student[]) => [...list].sort((a, b) => riskOrder[a.risk] - riskOrder[b.risk]);
export const className = (id: string) => classes.find((c) => c.id === id)?.name ?? "-";

export type MaterialType = "Lembar kerja" | "Presentasi" | "Bacaan" | "Video" | "Panduan belajar" | "Rubrik";
export const materialTypes: MaterialType[] = ["Lembar kerja", "Presentasi", "Bacaan", "Video", "Panduan belajar", "Rubrik"];
export type FileFormat = "PDF" | "DOCX" | "PPTX" | "MP4";
export type AiStatus = "siap" | "proses" | "tidak";

// Hanya PDF yang diproses AI menjadi ringkasan, konsep kunci, flashcard, dan kuis.
// Format lain tetap bisa disimpan & dibagikan sebagai lampiran. Ubah di sini jika aturannya berubah.
export const AI_FORMATS: FileFormat[] = ["PDF"];
export const canProcessWithAi = (f: FileFormat) => AI_FORMATS.includes(f);
export const formatOf = (filename: string): FileFormat | null => {
  const ext = filename.split(".").pop()?.toLowerCase();
  return ext === "pdf" ? "PDF" : ext === "docx" ? "DOCX" : ext === "pptx" ? "PPTX" : ext === "mp4" ? "MP4" : null;
};

export type Material = {
  id: string; title: string; meta: string; format: FileFormat; type: MaterialType; course: string;
  updated: string; sizeMB: number; shared: boolean; ai: AiStatus; needsReview?: boolean;
};

const rawMaterials: Omit<Material, "ai">[] = [
  { id: "m1", title: "Ecosystems field study guide", meta: "PDF · 12 halaman", format: "PDF", type: "Lembar kerja", course: "AP Biology", updated: "2026-10-20", sizeMB: 4.8, shared: true },
  { id: "m2", title: "Cell structure lab slides", meta: "Slide · 28 slide", format: "PPTX", type: "Presentasi", course: "AP Biology", updated: "2026-10-19", sizeMB: 8.1, shared: true },
  { id: "m13", title: "Cell division study notes", meta: "PDF · 14 halaman", format: "PDF", type: "Panduan belajar", course: "AP Biology", updated: "2026-10-18", sizeMB: 2.4, shared: true },
  { id: "m3", title: "Week 4 reading pack", meta: "PDF · 34 halaman", format: "PDF", type: "Bacaan", course: "English Literature", updated: "2026-09-28", sizeMB: 12.3, shared: false },
  { id: "m4", title: "Carbon cycle explainer", meta: "Video · 08:42", format: "MP4", type: "Video", course: "Chemistry 101", updated: "2026-09-25", sizeMB: 126, shared: true },
  { id: "m5", title: "Genetics vocabulary set", meta: "PDF · 6 halaman", format: "PDF", type: "Panduan belajar", course: "AP Biology", updated: "2026-09-22", sizeMB: 0.7, shared: false },
  { id: "m6", title: "Lab report rubric", meta: "PDF · 2 halaman", format: "PDF", type: "Rubrik", course: "Semua kelas", updated: "2026-09-18", sizeMB: 0.3, shared: true },
  { id: "m7", title: "Integration practice set", meta: "PDF · 8 halaman", format: "PDF", type: "Lembar kerja", course: "Calculus II", updated: "2026-09-10", sizeMB: 2.1, shared: false, needsReview: true },
  { id: "m8", title: "Cold War timeline slides", meta: "Slide · 22 slide", format: "PPTX", type: "Presentasi", course: "World History", updated: "2026-08-30", sizeMB: 6.4, shared: true, needsReview: true },
  { id: "m9", title: "Newton's laws demo", meta: "Video · 12:10", format: "MP4", type: "Video", course: "Physics", updated: "2026-08-14", sizeMB: 98, shared: false, needsReview: true },
  { id: "m10", title: "Poetry analysis guide", meta: "PDF · 10 halaman", format: "PDF", type: "Panduan belajar", course: "English Literature", updated: "2026-07-21", sizeMB: 1.9, shared: false, needsReview: true },
  { id: "m11", title: "Periodic table quick reference", meta: "PDF · 1 halaman", format: "PDF", type: "Bacaan", course: "Chemistry 101", updated: "2026-06-02", sizeMB: 0.5, shared: true, needsReview: true },
  { id: "m12", title: "Kinematics worksheet", meta: "PDF · 5 halaman", format: "PDF", type: "Lembar kerja", course: "Physics", updated: "2026-05-18", sizeMB: 1.2, shared: false, needsReview: true },
];
export const materials: Material[] = rawMaterials.map((m) => ({ ...m, ai: canProcessWithAi(m.format) ? "siap" : "tidak" }));
export const courseOptions = ["Semua kelas", ...classes.map((c) => c.name)];

export const fmtDate = (iso: string) =>
  new Intl.DateTimeFormat("id-ID", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(new Date(iso));
export const fmtSize = (mb: number) =>
  mb >= 1000 ? `${(mb / 1024).toFixed(1)} GB` : mb < 1 ? `${Math.round(mb * 1024)} KB` : `${Number(mb.toFixed(1))} MB`;
