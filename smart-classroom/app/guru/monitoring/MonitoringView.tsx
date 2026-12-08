"use client";

import Link from "next/link";
import { useState } from "react";
import { AlertTriangle, Check, Sparkles, TrendingUp, Users, BookOpen } from "lucide-react";
import LineChart from "@/components/guru/LineChart";
import { Card, EmptyState, PageHeader, RiskBadge, StatCard, TopicList } from "@/components/ui";
import { className, classes, getAnalytics, sortByRisk, students, weekLabels, type Risk } from "@/lib/data";

const filters: { key: Risk | "all"; label: string }[] = [
  { key: "all", label: "Semua" }, { key: "high", label: "Tinggi" }, { key: "medium", label: "Sedang" }, { key: "low", label: "Rendah" },
];

export default function MonitoringView({ initialClass }: { initialClass: string }) {
  const [classId, setClassId] = useState(initialClass);
  const [risk, setRisk] = useState<Risk | "all">("all");
  const [generated, setGenerated] = useState<Record<string, boolean>>({});

  const { weeks, topics } = getAnalytics(classId);
  const latest = weeks[weeks.length - 1];
  const delta = latest - weeks[weeks.length - 2];
  const scoped = students.filter((s) => classId === "all" || s.classId === classId);
  const list = sortByRisk(scoped.filter((s) => risk === "all" || s.risk === risk));
  const weakest = topics[0];
  const needsHelp = weakest && weakest.score < 75;
  const label = classId === "all" ? "semua kelas" : className(classId);

  return (
    <>
      <PageHeader
        title="Analitik kelas & kesenjangan pemahaman"
        description="Pantau penguasaan materi, temukan siswa yang perlu perhatian, dan dapatkan rekomendasi remedial dari AI."
        action={
          <select value={classId} onChange={(e) => { setClassId(e.target.value); setRisk("all"); }} aria-label="Pilih kelas" className="input w-auto cursor-pointer">
            <option value="all">Semua kelas</option>
            {classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Rata-rata nilai" value={`${latest}%`} hint={`${delta >= 0 ? "+" : ""}${delta}% dari minggu lalu`} icon={<TrendingUp size={20} strokeWidth={1.75} />} />
        <StatCard label="Jumlah siswa" value={classId === "all" ? classes.reduce((s, c) => s + c.students, 0) : classes.find((c) => c.id === classId)!.students} icon={<Users size={20} strokeWidth={1.75} />} />
        <StatCard label="Siswa berisiko tinggi/sedang" value={scoped.filter((s) => s.risk !== "low").length} icon={<AlertTriangle size={20} strokeWidth={1.75} />} />
        <StatCard label="Topik kesenjangan kritis" value={topics.filter((t) => t.score < 60).length} hint="Skor di bawah 60%" icon={<BookOpen size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        <div className="space-y-6 lg:col-span-3">
          <Card title="Rata-rata nilai per minggu" action={<span className="text-xs text-muted">{label}</span>}>
            <LineChart data={weeks} labels={weekLabels} title={`Rata-rata nilai ${label} per minggu`} />
          </Card>
          <Card title="Penguasaan topik" action={<span className="text-xs text-muted">Terlemah lebih dulu</span>}>
            <TopicList topics={topics} />
          </Card>
        </div>

        <div className="space-y-6 lg:col-span-2">
          <Card title="Siswa perlu perhatian">
            <div className="mb-4 flex flex-wrap gap-2" role="group" aria-label="Filter tingkat risiko">
              {filters.map((f) => (
                <button key={f.key} type="button" onClick={() => setRisk(f.key)} aria-pressed={risk === f.key} className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition-colors ${risk === f.key ? "border-navy bg-navy text-white" : "border-line bg-white text-ink hover:bg-canvas"}`}>
                  {f.label}
                </button>
              ))}
            </div>
            {list.length === 0 ? (
              <EmptyState icon={<Check size={20} />} title="Tidak ada siswa" description="Tidak ada siswa pada filter ini." />
            ) : (
              <ul className="space-y-2">
                {list.map((s) => (
                  <li key={s.id} className="flex items-center justify-between gap-3 rounded-lg bg-canvas px-3.5 py-3">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium">{s.name}</p>
                      <p className="truncate text-xs text-muted">{classId === "all" && `${className(s.classId)} · `}{s.gap}</p>
                    </div>
                    <RiskBadge risk={s.risk} />
                  </li>
                ))}
              </ul>
            )}
          </Card>

          <Card title="Rekomendasi remedial AI" action={<Sparkles size={18} className="text-muted" />}>
            {!needsHelp ? (
              <p className="text-sm text-muted">Semua topik di {label} sudah di atas 75%. Belum ada remedial yang perlu dibuat.</p>
            ) : (
              <>
                <p className="text-sm leading-relaxed">
                  Topik <span className="font-semibold">{weakest.name}</span> baru dikuasai {weakest.score}%. AI menyiapkan ringkasan ulang, 5 flashcard, dan kuis remedial untuk {label}.
                </p>
                {generated[weakest.name] ? (
                  <div className="mt-4 rounded-lg bg-success-soft px-3.5 py-3 text-sm text-success-ink">
                    <p className="flex items-center gap-2 font-medium"><Check size={16} />Paket remedial dibuat</p>
                    <p className="mt-1">Tinjau dulu sebelum dibagikan ke siswa. <Link href="/guru/materi" className="font-medium underline underline-offset-4">Buka di Materi</Link></p>
                  </div>
                ) : (
                  // TODO: panggil API AI (mis. POST /api/remedial { classId, topic }) lalu simpan hasilnya ke MySQL
                  <button type="button" onClick={() => setGenerated((g) => ({ ...g, [weakest.name]: true }))} className="btn-primary mt-4 w-full">Buat paket remedial</button>
                )}
              </>
            )}
          </Card>
        </div>
      </div>
    </>
  );
}
