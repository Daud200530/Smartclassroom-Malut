import Link from "next/link";
import { ChevronRight, Clock, GraduationCap, TrendingUp, Users } from "lucide-react";
import { Card, ProgressBar, RiskBadge, StatCard, TopicList, Badge } from "@/components/ui";
import LineChart from "@/components/guru/LineChart";
import MaterialIcon from "@/components/guru/MaterialIcon";
import { classes, fmtDate, getAnalytics, materials, sortByRisk, students, weekLabels, className } from "@/lib/data";

export const dynamic = "force-dynamic";

const ViewAll = ({ href }: { href: string }) => (
  <Link href={href} className="link">Lihat semua <ChevronRight size={16} /></Link>
);

export default function Dashboard() {
  const { weeks, topics } = getAnalytics("all");
  const totalStudents = classes.reduce((s, c) => s + c.students, 0);
  const latest = weeks[weeks.length - 1];
  const delta = latest - weeks[weeks.length - 2];
  const today = new Intl.DateTimeFormat("id-ID", { dateStyle: "full", timeZone: "Asia/Jakarta" }).format(new Date());
  const todayClasses = classes.filter((c) => c.next.startsWith("Hari ini"));
  const recent = [...materials].sort((a, b) => b.updated.localeCompare(a.updated)).slice(0, 3);

  return (
    <>
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight">Halo, Pak Rudy!</h1>
        <p className="mt-1 text-sm text-muted">{today}</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Jumlah siswa" value={totalStudents} hint="Dari semua kelas aktif" icon={<Users size={20} strokeWidth={1.75} />} />
        <StatCard label="Total kelas" value={classes.length} hint={`${todayClasses.length} kelas mengajar hari ini`} icon={<GraduationCap size={20} strokeWidth={1.75} />} />
        <StatCard label="Rata-rata nilai siswa" value={`${latest}%`} hint={`${delta >= 0 ? "+" : ""}${delta}% dari minggu lalu`} icon={<TrendingUp size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card title="Materi terbaru" action={<ViewAll href="/guru/materi" />}>
          <ul className="divide-y divide-line">
            {recent.map((m) => (
              <li key={m.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                <MaterialIcon type={m.type} />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{m.title}</p>
                  <p className="text-xs text-muted">{m.meta} · {fmtDate(m.updated)}</p>
                </div>
                {m.shared ? <Badge tone="success">Dibagikan</Badge> : <span className="text-xs text-muted">Draf</span>}
              </li>
            ))}
          </ul>
        </Card>

        <Card title="Siswa perlu perhatian" action={<ViewAll href="/guru/monitoring" />}>
          <ul className="space-y-2">
            {sortByRisk(students).slice(0, 4).map((s) => (
              <li key={s.id} className="flex items-center justify-between gap-3 rounded-lg bg-canvas px-3.5 py-3">
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium">{s.name}</p>
                  <p className="truncate text-xs text-muted">{className(s.classId)} · {s.gap}</p>
                </div>
                <RiskBadge risk={s.risk} />
              </li>
            ))}
          </ul>
        </Card>

        <Card title="Penguasaan topik" action={<span className="text-xs text-muted">Terlemah lebih dulu</span>}>
          <TopicList topics={topics.slice(0, 4)} />
        </Card>

        <Card title="Rata-rata nilai kelas" action={<span className="text-xs text-muted">4 minggu terakhir</span>}>
          <LineChart data={weeks} labels={weekLabels} title="Rata-rata nilai seluruh kelas per minggu" />
        </Card>
      </div>

      <Card title="Jadwal mengajar hari ini" className="mt-6" action={<ViewAll href="/guru/kelas" />}>
        {todayClasses.length === 0 ? (
          <p className="text-sm text-muted">Tidak ada jadwal mengajar hari ini.</p>
        ) : (
          <ul className="grid gap-3 sm:grid-cols-2">
            {todayClasses.map((c) => (
              <li key={c.id} className="rounded-lg border border-line p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium">{c.name}</p>
                  <span className="flex items-center gap-1.5 text-sm text-muted"><Clock size={15} />{c.next.replace("Hari ini, ", "")}</span>
                </div>
                <p className="mt-1 text-xs text-muted">{c.students} siswa · progres silabus {c.progress}%</p>
                <div className="mt-3"><ProgressBar value={c.progress} label={`Progres silabus ${c.name}`} /></div>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </>
  );
}
