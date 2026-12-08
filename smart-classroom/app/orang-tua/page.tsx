import Link from "next/link";
import { CalendarCheck, CheckCircle2, ChevronRight, ClipboardList, TrendingUp } from "lucide-react";
import { Card, MasteryBadge, StatCard } from "@/components/ui";
import LineChart from "@/components/guru/LineChart";
import { className, fmtDate, weekLabels } from "@/lib/data";
import { attendanceCounts, emilyAttendance } from "@/lib/attendance";
import { activities, me, myAverage, myTopics, myWeeks, overallProgress, parent, quizzes } from "@/lib/student-data";

const ViewAll = ({ href }: { href: string }) => <Link href={href} className="link">Lihat semua <ChevronRight size={16} /></Link>;

export default function OrtuDashboard() {
  const delta = myWeeks[3] - myWeeks[2];
  const attention = [...myTopics].filter((t) => t.score < 80).sort((a, b) => a.score - b.score).slice(0, 3);

  return (
    <>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight">Halo, {parent.first}!</h1>
        <p className="mt-1 text-sm text-muted">Memantau perkembangan belajar <span className="font-medium text-ink">{me.name}</span> · Kelas {me.grade}</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Rata-rata nilai" value={`${myAverage}%`} hint={`${delta >= 0 ? "+" : ""}${delta}% dari minggu lalu`} icon={<TrendingUp size={20} strokeWidth={1.75} />} />
        <StatCard label="Progres belajar" value={`${overallProgress}%`} hint="Rata-rata seluruh kelas" icon={<CheckCircle2 size={20} strokeWidth={1.75} />} />
        <StatCard label="Kuis selesai" value={quizzes.length} icon={<ClipboardList size={20} strokeWidth={1.75} />} />
        <StatCard label="Kehadiran" value={`${attendanceCounts(emilyAttendance).pct}%`} hint="Dari absensi wajah & manual" icon={<CalendarCheck size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card title="Perkembangan nilai" action={<span className="text-xs text-muted">4 minggu terakhir</span>}>
          <LineChart data={myWeeks} labels={weekLabels} title={`Rata-rata nilai ${me.first} per minggu`} />
        </Card>

        <div className="space-y-6">
          <Card title="Topik yang perlu diperhatikan" action={<ViewAll href="/orang-tua/wawasan" />}>
            <ul className="space-y-2">
              {attention.map((t) => (
                <li key={t.name} className="flex items-center justify-between gap-3 rounded-lg bg-canvas px-3.5 py-3">
                  <div className="min-w-0"><p className="truncate text-sm font-medium">{t.name}</p><p className="text-xs text-muted">{className(t.classId)} · skor {t.score}</p></div>
                  <MasteryBadge score={t.score} />
                </li>
              ))}
            </ul>
          </Card>

          <Card title="Aktivitas terbaru" action={<ViewAll href="/orang-tua/perkembangan" />}>
            <ul className="space-y-3">
              {activities.slice(0, 3).map((a) => (
                <li key={a.id} className="flex gap-3 text-sm">
                  <span className="mt-1.5 size-2 shrink-0 rounded-full bg-line" aria-hidden />
                  <div><p>{a.text}</p><p className="text-xs text-muted">{fmtDate(a.date)}</p></div>
                </li>
              ))}
            </ul>
          </Card>
        </div>
      </div>
    </>
  );
}
