import Link from "next/link";
import { Clock, User } from "lucide-react";
import { PageHeader, ProgressBar } from "@/components/ui";
import { classes } from "@/lib/data";
import { TEACHER, classTopics, myClassIds, myClassProgress } from "@/lib/student-data";

export default function KelasSaya() {
  const mine = classes.filter((c) => myClassIds.includes(c.id));
  return (
    <>
      <PageHeader title="Kelas saya" description="Daftar kelas yang kamu ikuti, lengkap dengan topik dan materinya." />
      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
        {mine.map((c) => {
          const topics = classTopics[c.id];
          const done = topics.filter((t) => t.status === "selesai").length;
          return (
            <article key={c.id} className="card flex flex-col overflow-hidden">
              <div className="h-1.5 bg-navy" aria-hidden />
              <div className="flex-1 p-5">
                <h2 className="text-lg font-semibold">{c.name}</h2>
                <p className="text-sm text-muted">Kelas {c.grade} · {c.code}</p>
                <span className="badge mt-3 bg-canvas text-muted">{c.subject}</span>
                <dl className="mt-4 space-y-2 text-sm text-muted">
                  <div className="flex items-center gap-2"><User size={16} /><dt className="sr-only">Guru</dt><dd>{TEACHER}</dd></div>
                  <div className="flex items-center gap-2"><Clock size={16} /><dt className="sr-only">Sesi berikutnya</dt><dd>Berikutnya: {c.next}</dd></div>
                </dl>
                <div className="mt-5">
                  <div className="mb-1.5 flex justify-between text-xs"><span className="text-muted">{done} dari {topics.length} topik selesai</span><span className="font-semibold tabular-nums">{myClassProgress[c.id]}%</span></div>
                  <ProgressBar value={myClassProgress[c.id]} label={`Progres ${c.name}`} />
                </div>
              </div>
              <div className="border-t border-line px-5 py-3"><Link href={`/siswa/kelas/${c.id}`} className="link">Buka kelas</Link></div>
            </article>
          );
        })}
      </div>
    </>
  );
}
