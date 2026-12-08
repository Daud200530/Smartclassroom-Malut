import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronLeft, Clock, User } from "lucide-react";
import { Card, EmptyState, PageHeader, ProgressBar } from "@/components/ui";
import MaterialIcon from "@/components/guru/MaterialIcon";
import { classes, fmtDate, materials } from "@/lib/data";
import { TEACHER, classTopics, myClassIds, myClassProgress, quizzes, quizScore, type TopicStatus } from "@/lib/student-data";
import { FileText } from "lucide-react";

const status: Record<TopicStatus, { label: string; cls: string }> = {
  selesai: { label: "Selesai", cls: "bg-success-soft text-success-ink" },
  berjalan: { label: "Sedang dipelajari", cls: "bg-canvas text-ink" },
  belum: { label: "Belum dimulai", cls: "bg-canvas text-muted" },
};

export default async function KelasDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const c = classes.find((x) => x.id === id);
  if (!c || !myClassIds.includes(id)) notFound();
  const topics = classTopics[id];
  const files = materials.filter((m) => m.shared && (m.course === c.name || m.course === "Semua kelas"));

  return (
    <>
      <Link href="/siswa/kelas" className="link mb-4"><ChevronLeft size={16} />Kelas saya</Link>
      <PageHeader
        title={c.name}
        description={`Kelas ${c.grade} · ${c.code}`}
        action={<Link href="/siswa/belajar" className="btn-primary">Buka Pusat Belajar</Link>}
      />
      <div className="mb-6 grid gap-4 sm:grid-cols-3">
        <div className="card flex items-center gap-3 p-4 text-sm"><User size={18} className="text-muted" /><div><p className="text-xs text-muted">Guru</p><p className="font-medium">{TEACHER}</p></div></div>
        <div className="card flex items-center gap-3 p-4 text-sm"><Clock size={18} className="text-muted" /><div><p className="text-xs text-muted">Sesi berikutnya</p><p className="font-medium">{c.next}</p></div></div>
        <div className="card p-4 text-sm"><div className="mb-2 flex justify-between"><span className="text-xs text-muted">Progres belajar</span><span className="font-semibold tabular-nums">{myClassProgress[id]}%</span></div><ProgressBar value={myClassProgress[id]} label="Progres belajar" /></div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Topik & mata pelajaran">
          <ul className="divide-y divide-line">
            {topics.map((t) => {
              const q = quizzes.find((x) => x.classId === id && x.topic === t.name);
              return (
                <li key={t.name} className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
                  <div><p className="text-sm font-medium">{t.name}</p>{q && <p className="text-xs text-muted">Skor kuis {quizScore(q)}</p>}</div>
                  <span className={`badge ${status[t.status].cls}`}>{status[t.status].label}</span>
                </li>
              );
            })}
          </ul>
        </Card>

        <Card title="Materi dari guru">
          {files.length === 0 ? (
            <EmptyState icon={<FileText size={20} />} title="Belum ada materi" description="Materi akan muncul setelah dibagikan guru." />
          ) : (
            <ul className="divide-y divide-line">
              {files.map((m) => (
                <li key={m.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                  <MaterialIcon type={m.type} />
                  <div className="min-w-0 flex-1"><p className="truncate text-sm font-medium">{m.title}</p><p className="text-xs text-muted">{m.type} · {m.meta} · {fmtDate(m.updated)}</p></div>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </>
  );
}
