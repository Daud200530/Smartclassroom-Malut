"use client";

import { useEffect, useRef, useState } from "react";
import { Camera, CameraOff, CircleCheck, Clock, ScanFace, UserCheck, UserX, FileText } from "lucide-react";
import { Card, PageHeader, StatCard } from "@/components/ui";
import { classes, fmtDate } from "@/lib/data";
import { attLabel, getRoster, type AttStatus } from "@/lib/attendance";
import { FACE_SIMULATION, simulateRecognition } from "@/lib/face";

type Mark = { status: AttStatus; method: "wajah" | "manual"; confidence?: number; time: string };
const statuses: AttStatus[] = ["hadir", "izin", "sakit", "alpha"];
const nowTime = () => new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" });
const initials = (n: string) => n.split(" ").map((w) => w[0]).slice(0, 2).join("");

export default function AbsensiPage() {
  const [classId, setClassId] = useState("bio");
  const [date, setDate] = useState("");
  const [marks, setMarks] = useState<Record<string, Mark>>({});
  const [saved, setSaved] = useState(false);
  const [camOn, setCamOn] = useState(false);
  const [camError, setCamError] = useState("");
  const [scanning, setScanning] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const roster = getRoster(classId);
  const cls = classes.find((c) => c.id === classId)!;
  const count = (s: AttStatus[]) => roster.filter((r) => marks[r.id] && s.includes(marks[r.id].status)).length;
  const unmarked = roster.filter((r) => !marks[r.id]).length;
  const pendingFace = roster.filter((r) => r.faceEnrolled && !marks[r.id]).length;

  useEffect(() => { setDate(new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10)); }, []);
  useEffect(() => { if (camOn && videoRef.current && streamRef.current) videoRef.current.srcObject = streamRef.current; }, [camOn]);
  useEffect(() => () => streamRef.current?.getTracks().forEach((t) => t.stop()), []);

  // Pemindaian: setiap 2,5 detik satu siswa terdaftar-wajah yang belum tercatat dikenali.
  useEffect(() => {
    if (!scanning) return;
    const t = setInterval(() => {
      setMarks((prev) => {
        const pending = getRoster(classId).filter((s) => s.faceEnrolled && !prev[s.id]).map((s) => s.id);
        const hit = simulateRecognition(pending); // TODO: ganti dengan pengenalan wajah dari <video> (lihat lib/face.ts)
        return hit ? { ...prev, [hit.id]: { status: "hadir", method: "wajah", confidence: hit.confidence, time: nowTime() } } : prev;
      });
      setSaved(false);
    }, 2500);
    return () => clearInterval(t);
  }, [scanning, classId]);
  useEffect(() => { if (scanning && pendingFace === 0) setScanning(false); }, [scanning, pendingFace]);

  async function startCam() {
    setCamError("");
    try {
      streamRef.current = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      setCamOn(true);
    } catch {
      setCamError("Kamera tidak dapat diakses. Izinkan akses kamera di browser, atau catat kehadiran secara manual.");
    }
  }
  function stopCam() {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null; setCamOn(false); setScanning(false);
  }
  function changeClass(id: string) { setClassId(id); setMarks({}); setSaved(false); setScanning(false); }
  function mark(id: string, status: AttStatus) {
    setMarks((p) => {
      if (p[id]?.status === status) { const n = { ...p }; delete n[id]; return n; }
      return { ...p, [id]: { status, method: "manual", time: nowTime() } };
    });
    setSaved(false);
  }
  function allPresent() {
    setMarks((p) => Object.fromEntries(roster.map((r) => [r.id, p[r.id] ?? { status: "hadir" as AttStatus, method: "manual" as const, time: nowTime() }])));
    setSaved(false);
  }
  function save() {
    // TODO: POST /api/absensi { classId, date, marks } → simpan ke MySQL; orang tua membaca dari data yang sama
    setSaved(true);
  }

  return (
    <>
      <PageHeader title="Absensi wajah" description="Catat kehadiran dengan pemindaian wajah. Kehadiran dapat dipantau langsung oleh orang tua." />

      <div className="mb-6 flex flex-wrap items-end gap-3">
        <label className="block"><span className="mb-1.5 block text-sm font-medium">Kelas</span>
          <select value={classId} onChange={(e) => changeClass(e.target.value)} className="input w-auto min-w-52 cursor-pointer">{classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select>
        </label>
        <label className="block"><span className="mb-1.5 block text-sm font-medium">Tanggal</span>
          <input type="date" value={date} onChange={(e) => { setDate(e.target.value); setMarks({}); setSaved(false); }} className="input w-auto cursor-pointer" />
        </label>
        <p className="pb-2.5 text-sm text-muted">{cls.next.startsWith("Hari ini") ? `Sesi: ${cls.next}` : date && fmtDate(date)}</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Hadir" value={count(["hadir"])} hint={`dari ${roster.length} siswa`} icon={<UserCheck size={20} strokeWidth={1.75} />} />
        <StatCard label="Izin / sakit" value={count(["izin", "sakit"])} icon={<FileText size={20} strokeWidth={1.75} />} />
        <StatCard label="Alpha" value={count(["alpha"])} icon={<UserX size={20} strokeWidth={1.75} />} />
        <StatCard label="Belum dicatat" value={unmarked} icon={<Clock size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        <Card title="Pemindaian wajah" className="lg:col-span-2 lg:self-start">
          <div className="relative aspect-video overflow-hidden rounded-lg bg-navy">
            {camOn ? (
              <>
                <video ref={videoRef} autoPlay playsInline muted className="size-full -scale-x-100 object-cover" />
                <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
                  <div className={`aspect-3/4 h-4/5 rounded-[45%] border-2 border-dashed ${scanning ? "border-white" : "border-white/50"}`} />
                </div>
                {scanning && <span className="absolute left-3 top-3 rounded-md bg-black/60 px-2 py-1 text-xs text-white">Memindai…</span>}
              </>
            ) : (
              <div className="flex size-full flex-col items-center justify-center gap-2 text-white/70"><CameraOff size={28} strokeWidth={1.5} /><span className="text-sm">Kamera belum aktif</span></div>
            )}
          </div>

          <div className="mt-4 flex flex-wrap gap-3">
            {!camOn ? (
              <button type="button" onClick={startCam} className="btn-primary"><Camera size={18} />Nyalakan kamera</button>
            ) : (
              <>
                <button type="button" onClick={() => setScanning(!scanning)} disabled={pendingFace === 0 && !scanning} className="btn-primary"><ScanFace size={18} />{scanning ? "Hentikan pindai" : "Mulai pindai"}</button>
                <button type="button" onClick={stopCam} className="btn-secondary">Matikan kamera</button>
              </>
            )}
          </div>
          {camError && <p role="alert" className="mt-3 text-sm text-danger-ink">{camError}</p>}
          {camOn && pendingFace === 0 && <p className="mt-3 text-sm text-muted">Semua siswa terdaftar-wajah sudah tercatat.</p>}
          <p className="mt-4 text-xs leading-relaxed text-muted">Siswa yang wajahnya belum terdaftar dicatat manual. Hasil pemindaian tetap bisa diubah di daftar siswa.</p>
          {FACE_SIMULATION && <p className="mt-2 rounded-lg bg-canvas px-3 py-2 text-xs text-muted">Pengenalan wajah masih mode simulasi. Hubungkan model pengenalan di <code>lib/face.ts</code>.</p>}
        </Card>

        <Card title={`Daftar siswa · ${cls.name}`} className="lg:col-span-3" action={<button type="button" onClick={allPresent} className="link cursor-pointer">Tandai semua hadir</button>}>
          <ul className="divide-y divide-line">
            {roster.map((s) => {
              const m = marks[s.id];
              return (
                <li key={s.id} className="flex flex-wrap items-center gap-3 py-3 first:pt-0 last:pb-0">
                  <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-canvas text-xs font-medium text-muted">{initials(s.name)}</span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium">{s.name}</p>
                    <p className="text-xs text-muted">
                      {m?.method === "wajah" ? `Dikenali ${m.confidence}% · ${m.time}` : m ? `Dicatat manual · ${m.time}` : s.faceEnrolled ? "Wajah terdaftar" : "Wajah belum terdaftar"}
                    </p>
                  </div>
                  <div className="flex gap-1" role="group" aria-label={`Status ${s.name}`}>
                    {statuses.map((st) => (
                      <button key={st} type="button" onClick={() => mark(s.id, st)} aria-pressed={m?.status === st}
                        className={`cursor-pointer rounded-md border px-2.5 py-1 text-xs font-medium transition-colors ${m?.status === st ? "border-navy bg-navy text-white" : "border-line bg-white text-ink hover:bg-canvas"}`}>{attLabel[st]}</button>
                    ))}
                  </div>
                </li>
              );
            })}
          </ul>

          <div className="mt-5 flex flex-wrap items-center gap-4 border-t border-line pt-4">
            <button type="button" onClick={save} disabled={unmarked > 0} className="btn-primary">Simpan absensi</button>
            {unmarked > 0 && <span className="text-xs text-muted">{unmarked} siswa belum dicatat</span>}
            {saved && <span className="flex items-center gap-1.5 text-sm text-success-ink" role="status"><CircleCheck size={16} />Absensi tersimpan dan dapat dilihat orang tua</span>}
          </div>
        </Card>
      </div>
    </>
  );
}
