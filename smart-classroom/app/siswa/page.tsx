import Link from "next/link";
import { CheckCircle2, ChevronRight, ClipboardList, TrendingUp, Clock } from "lucide-react";
import { Card, ProgressBar, StatCard } from "@/components/ui";
import LineChart from "@/components/guru/LineChart";
import MaterialIcon from "@/components/guru/MaterialIcon";
import { className, fmtDate, materials, weekLabels } from "@/lib/data";
import { me, myAverage, myClassIds, myClassProgress, myWeeks, overallProgress, quizzes, studentRecs, upcoming } from "@/lib/student-data";

const ViewAll = ({ href }: { href: string }) => <Link href={href} className="link">Lihat semua <ChevronRight size={16} /></Link>;

export default function SiswaDashboard() {
  const names = myClassIds.map(className);
  const recent = materials.filter((m) => m.shared && (m.course === "Semua kelas" || names.includes(m.course))).sort((a, b) => b.updated.localeCompare(a.updated)).slice(0, 3);
  const delta = myWeeks[3] - myWeeks[2];

  return (
    <>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight">Halo, {me.first}!</h1>
        <p className="mt-1 text-sm text-muted">Lanjutkan belajarmu hari ini.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Rata-rata nilai" value={`${myAverage}%`} hint={`${delta >= 0 ? "+" : ""}${delta}% dari minggu lalu`} icon={<TrendingUp size={20} strokeWidth={1.75} />} />
        <StatCard label="Progres belajar" value={`${overallProgress}%`} hint={`${myClassIds.length} kelas diikuti`} icon={<CheckCircle2 size={20} strokeWidth={1.75} />} />
        <StatCard label="Kuis selesai" value={quizzes.length} hint={`${upcoming.length} kuis mendatang`} icon={<ClipboardList size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card title="Progres belajar per kelas" action={<ViewAll href="/siswa/kelas" />}>
          <ul className="space-y-4">
            {myClassIds.map((id) => (
              <li key={id}>
                <div className="mb-1.5 flex justify-between text-sm"><span className="font-medium">{className(id)}</span><span className="font-semibold tabular-nums">{myClassProgress[id]}%</span></div>
                <ProgressBar value={myClassProgress[id]} label={`Progres ${className(id)}`} />
              </li>
            ))}
          </ul>
        </Card>

        <Card title="Rekomendasi untuk kamu" action={<ViewAll href="/siswa/rekomendasi" />}>
          <ul className="space-y-2">
            {studentRecs.slice(0, 3).map((r) => (
              <li key={r.id} className="rounded-lg bg-canvas px-3.5 py-3">
                <p className="text-sm font-medium">{r.title}</p>
                <p className="text-xs text-muted">{r.reason}</p>
              </li>
            ))}
          </ul>
        </Card>

        <Card title="Materi terbaru" action={<ViewAll href="/siswa/belajar" />}>
          <ul className="divide-y divide-line">
            {recent.map((m) => (
              <li key={m.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                <MaterialIcon type={m.type} />
                <div className="min-w-0 flex-1"><p className="truncate text-sm font-medium">{m.title}</p><p className="text-xs text-muted">{m.course} · {fmtDate(m.updated)}</p></div>
              </li>
            ))}
          </ul>
        </Card>

        <Card title="Kuis mendatang">
          <ul className="space-y-2">
            {upcoming.map((u) => (
              <li key={u.id} className="flex items-center justify-between gap-3 rounded-lg border border-line px-3.5 py-3">
                <div><p className="text-sm font-medium">{u.title}</p><p className="text-xs text-muted">{className(u.classId)}</p></div>
                <span className="flex items-center gap-1.5 text-xs text-muted"><Clock size={14} />{u.due}</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>

      <Card title="Perkembangan nilai" className="mt-6" action={<span className="text-xs text-muted">4 minggu terakhir</span>}>
        <LineChart data={myWeeks} labels={weekLabels} title="Rata-rata nilai per minggu" />
      </Card>
    </>
  );
}
