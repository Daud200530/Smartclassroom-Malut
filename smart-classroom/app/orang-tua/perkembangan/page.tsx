import { Card, PageHeader, ProgressBar } from "@/components/ui";
import LineChart from "@/components/guru/LineChart";
import { className, fmtDate, weekLabels } from "@/lib/data";
import { activities, me, myClassIds, myClassProgress, myTopics, myWeeks } from "@/lib/student-data";

export default function Perkembangan() {
  return (
    <>
      <PageHeader title="Perkembangan anak" description={`Grafik nilai, progres per mata pelajaran, dan riwayat aktivitas belajar ${me.first}.`} />
      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Grafik perkembangan nilai"><LineChart data={myWeeks} labels={weekLabels} title="Rata-rata nilai per minggu" /></Card>

        <Card title="Progres per mata pelajaran">
          <ul className="space-y-5">
            {myClassIds.map((id) => {
              const scores = myTopics.filter((t) => t.classId === id);
              const avg = Math.round(scores.reduce((s, t) => s + t.score, 0) / scores.length);
              return (
                <li key={id}>
                  <div className="mb-1.5 flex items-center justify-between text-sm"><span className="font-medium">{className(id)}</span><span className="text-xs text-muted">Rata-rata nilai {avg}</span></div>
                  <ProgressBar value={myClassProgress[id]} label={`Progres ${className(id)}`} />
                  <p className="mt-1 text-xs text-muted">{myClassProgress[id]}% materi dipelajari</p>
                </li>
              );
            })}
          </ul>
        </Card>
      </div>

      <Card title="Riwayat aktivitas belajar" className="mt-6">
        <ul className="divide-y divide-line">
          {activities.map((a) => (
            <li key={a.id} className="flex flex-wrap items-baseline justify-between gap-2 py-3 text-sm first:pt-0 last:pb-0">
              <span>{a.text}</span><span className="text-xs text-muted">{fmtDate(a.date)}</span>
            </li>
          ))}
        </ul>
      </Card>
    </>
  );
}
