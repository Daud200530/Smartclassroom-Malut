import Link from "next/link";
import { BookOpen, ClipboardList, TrendingUp } from "lucide-react";
import { Card, MasteryBadge, PageHeader, StatCard, TopicList } from "@/components/ui";
import LineChart from "@/components/guru/LineChart";
import QuizTable from "@/components/QuizTable";
import { className, weekLabels } from "@/lib/data";
import { lessonForTopic } from "@/lib/lessons";
import { myAverage, myTopics, myWeeks, quizzes } from "@/lib/student-data";

export default function Progres() {
  const sorted = [...myTopics].sort((a, b) => a.score - b.score);
  const review = sorted.filter((t) => t.score < 80);
  const delta = myWeeks[3] - myWeeks[2];

  return (
    <>
      <PageHeader title="Progres saya" description="Riwayat nilai kuis, perkembangan belajar, dan topik yang perlu dipelajari lagi." />
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Rata-rata nilai" value={`${myAverage}%`} hint={`${delta >= 0 ? "+" : ""}${delta}% dari minggu lalu`} icon={<TrendingUp size={20} strokeWidth={1.75} />} />
        <StatCard label="Kuis selesai" value={quizzes.length} icon={<ClipboardList size={20} strokeWidth={1.75} />} />
        <StatCard label="Topik perlu diulang" value={review.length} hint="Skor di bawah 80%" icon={<BookOpen size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card title="Grafik perkembangan nilai"><LineChart data={myWeeks} labels={weekLabels} title="Rata-rata nilai per minggu" /></Card>
        <Card title="Hasil per topik" action={<span className="text-xs text-muted">Terlemah lebih dulu</span>}><TopicList topics={sorted} /></Card>
      </div>

      <Card title="Topik yang perlu dipelajari kembali" className="mt-6">
        <ul className="grid gap-3 sm:grid-cols-2">
          {review.map((t) => {
            const l = lessonForTopic(t.name);
            return (
              <li key={t.name} className="flex items-center justify-between gap-3 rounded-lg border border-line p-4">
                <div className="min-w-0"><p className="truncate text-sm font-medium">{t.name}</p><p className="mb-1.5 text-xs text-muted">{className(t.classId)} · {t.score}%</p><MasteryBadge score={t.score} /></div>
                {l && <Link href={`/siswa/belajar?materi=${l.id}`} className="btn-secondary shrink-0">Pelajari</Link>}
              </li>
            );
          })}
        </ul>
      </Card>

      <section className="card mt-6 overflow-hidden">
        <h2 className="px-5 pb-3 pt-5 text-base font-semibold">Riwayat nilai kuis</h2>
        <QuizTable rows={quizzes} />
      </section>
    </>
  );
}
