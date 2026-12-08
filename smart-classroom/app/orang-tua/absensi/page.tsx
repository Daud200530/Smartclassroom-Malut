"use client";

import { useState } from "react";
import { CalendarCheck, CircleCheck, FileText, UserX } from "lucide-react";
import FilterChips from "@/components/Chips";
import { Badge, Card, PageHeader, StatCard, type Tone } from "@/components/ui";
import { className, fmtDate } from "@/lib/data";
import { attLabel, attendanceCounts, emilyAttendance, type AttStatus } from "@/lib/attendance";
import { me, myClassIds } from "@/lib/student-data";

const tone: Record<AttStatus, Tone> = { hadir: "success", izin: "warning", sakit: "warning", alpha: "danger" };

export default function AbsensiOrtu() {
  const [cls, setCls] = useState("all");
  const rows = emilyAttendance.filter((r) => cls === "all" || r.classId === cls);
  const c = attendanceCounts(rows);
  const alphas = emilyAttendance.filter((r) => r.status === "alpha");

  return (
    <>
      <PageHeader title="Absensi" description={`Kehadiran ${me.first} di setiap kelas, dicatat guru lewat absensi wajah atau secara manual.`} />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Tingkat kehadiran" value={`${c.pct}%`} hint={`${rows.length} sesi tercatat`} icon={<CalendarCheck size={20} strokeWidth={1.75} />} />
        <StatCard label="Hadir" value={c.hadir} icon={<CircleCheck size={20} strokeWidth={1.75} />} />
        <StatCard label="Izin / sakit" value={c.izin} icon={<FileText size={20} strokeWidth={1.75} />} />
        <StatCard label="Alpha" value={c.alpha} hint="Tanpa keterangan" icon={<UserX size={20} strokeWidth={1.75} />} />
      </div>

      {alphas.length > 0 && (
        <Card title="Perlu perhatian" className="mt-6">
          <ul className="space-y-1.5 text-sm">
            {alphas.map((a) => <li key={a.id}>{me.first} tercatat <span className="font-medium">alpha</span> di {className(a.classId)} pada {fmtDate(a.date)}. Jika ada keterangan, sampaikan ke guru.</li>)}
          </ul>
        </Card>
      )}

      <div className="mb-4 mt-6">
        <FilterChips label="Filter mata pelajaran" value={cls} onChange={setCls} options={[{ key: "all", label: "Semua" }, ...myClassIds.map((id) => ({ key: id, label: className(id) }))]} />
      </div>
      <section className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full min-w-140 text-left text-sm">
            <thead className="border-b border-line bg-canvas/60 text-xs text-muted">
              <tr><th className="py-3 pl-5 font-medium">Tanggal</th><th className="py-3 font-medium">Mata pelajaran</th><th className="py-3 font-medium">Status</th><th className="py-3 font-medium">Dicatat lewat</th><th className="py-3 pr-5 font-medium">Jam</th></tr>
            </thead>
            <tbody className="divide-y divide-line">
              {rows.map((r) => (
                <tr key={r.id}>
                  <td className="py-3 pl-5 pr-4">{fmtDate(r.date)}</td>
                  <td className="py-3 pr-4 text-muted">{className(r.classId)}</td>
                  <td className="py-3 pr-4"><Badge tone={tone[r.status]}>{attLabel[r.status]}</Badge></td>
                  <td className="py-3 pr-4 text-muted">{r.method === "wajah" ? "Pengenalan wajah" : "Dicatat guru"}</td>
                  <td className="py-3 pr-5 tabular-nums text-muted">{r.time || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
