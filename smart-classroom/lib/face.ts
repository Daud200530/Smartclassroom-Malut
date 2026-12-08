// ============================================================
//  PENGENALAN WAJAH — MASIH SIMULASI
//  Fungsi di bawah hanya memilih siswa secara acak agar alur UI bisa dicoba.
//  Ganti dengan pengenalan wajah sungguhan, misalnya:
//   1. Saat pendaftaran wajah: ambil foto siswa (dengan persetujuan siswa/orang tua),
//      hitung embedding wajah dan simpan di MySQL.
//   2. Saat absensi: deteksi wajah dari <video> (mis. face-api.js / MediaPipe),
//      hitung embedding, cocokkan ke siswa di kelas tersebut, kembalikan { id, confidence }.
//  Disarankan pencocokan dilakukan di server dan hanya terhadap siswa kelas yang dipilih.
// ============================================================
export const FACE_SIMULATION = true;

export function simulateRecognition(candidateIds: string[]): { id: string; confidence: number } | null {
  if (candidateIds.length === 0) return null;
  const id = candidateIds[Math.floor(Math.random() * candidateIds.length)];
  return { id, confidence: 90 + Math.floor(Math.random() * 9) };
}
