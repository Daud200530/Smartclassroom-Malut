import { myClassIds } from "./student-data";

export type AttStatus = "hadir" | "izin" | "sakit" | "alpha";
export const attLabel: Record<AttStatus, string> = { hadir: "Hadir", izin: "Izin", sakit: "Sakit", alpha: "Alpha" };

export type RosterStudent = { id: string; name: string; faceEnrolled: boolean };
const pool: RosterStudent[] = [
  { id: "emily", name: "Emily Stone", faceEnrolled: true },
  { id: "john", name: "John Davis", faceEnrolled: false },
  { id: "carlos", name: "Carlos Vance", faceEnrolled: true },
  { id: "maya", name: "Maya Putri", faceEnrolled: true },
  { id: "rafi", name: "Rafi Pratama", faceEnrolled: true },
  { id: "nadia", name: "Nadia Salsabila", faceEnrolled: true },
  { id: "andi", name: "Andi Wijaya", faceEnrolled: true },
  { id: "sinta", name: "Sinta Maharani", faceEnrolled: true },
  { id: "bima", name: "Bima Saputra", faceEnrolled: true },
  { id: "lia", name: "Lia Anggraini", faceEnrolled: true },
  { id: "dimas", name: "Dimas Prakoso", faceEnrolled: true },
  { id: "putri", name: "Putri Ayu", faceEnrolled: false },
];

// Daftar siswa contoh per kelas (ganti dengan query MySQL: siswa yang terdaftar di kelas).
export function getRoster(classId: string): RosterStudent[] {
  const others = pool.filter((s) => s.id !== "emily");
  const offset = (classId.length * 3) % others.length;
  const rotated = [...others.slice(offset), ...others.slice(0, offset)];
  return myClassIds.includes(classId) ? [pool[0], ...rotated.slice(0, 7)] : rotated.slice(0, 8);
}

// Riwayat kehadiran Emily Stone (dibaca di sisi orang tua).
export type AttRecord = { id: string; date: string; classId: string; status: AttStatus; method: "wajah" | "manual"; time: string };
export const emilyAttendance: AttRecord[] = [
  { id: "r1", date: "2026-11-20", classId: "bio", status: "hadir", method: "wajah", time: "07.28" },
  { id: "r2", date: "2026-11-20", classId: "calc", status: "hadir", method: "wajah", time: "09.02" },
  { id: "r3", date: "2026-11-19", classId: "lit", status: "hadir", method: "wajah", time: "10.58" },
  { id: "r4", date: "2026-11-19", classId: "chem", status: "hadir", method: "manual", time: "11.33" },
  { id: "r5", date: "2026-11-18", classId: "bio", status: "sakit", method: "manual", time: "" },
  { id: "r6", date: "2026-11-18", classId: "calc", status: "sakit", method: "manual", time: "" },
  { id: "r7", date: "2026-11-17", classId: "chem", status: "hadir", method: "wajah", time: "11.29" },
  { id: "r8", date: "2026-11-17", classId: "lit", status: "hadir", method: "wajah", time: "10.57" },
  { id: "r9", date: "2026-11-16", classId: "bio", status: "hadir", method: "wajah", time: "07.30" },
  { id: "r10", date: "2026-11-13", classId: "calc", status: "alpha", method: "manual", time: "" },
  { id: "r11", date: "2026-11-13", classId: "bio", status: "hadir", method: "wajah", time: "07.26" },
  { id: "r12", date: "2026-11-12", classId: "chem", status: "izin", method: "manual", time: "" },
  { id: "r13", date: "2026-11-11", classId: "lit", status: "hadir", method: "wajah", time: "10.59" },
  { id: "r14", date: "2026-11-10", classId: "bio", status: "hadir", method: "wajah", time: "07.31" },
];
export const attendanceCounts = (rows: AttRecord[]) => ({
  hadir: rows.filter((r) => r.status === "hadir").length,
  izin: rows.filter((r) => r.status === "izin" || r.status === "sakit").length,
  alpha: rows.filter((r) => r.status === "alpha").length,
  pct: rows.length ? Math.round((rows.filter((r) => r.status === "hadir").length / rows.length) * 100) : 0,
});
