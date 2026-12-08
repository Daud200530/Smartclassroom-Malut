import { Check } from "lucide-react";
import { Card, PageHeader, UnderstandBadge } from "@/components/ui";
import { className } from "@/lib/data";
import { me, myTopics } from "@/lib/student-data";

export default function Wawasan() {
  const understood = myTopics.filter((t) => t.score >= 80);
  const practice = myTopics.filter((t) => t.score < 80).sort((a, b) => a.score - b.score);
  return (
    <>
      <PageHeader title="Wawasan belajar" description={`Topik yang sudah dipahami ${me.first} dan topik yang masih membutuhkan latihan tambahan.`} />
      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Masih membutuhkan latihan" action={<span className="text-xs text-muted">{practice.length} topik</span>}>
          <ul className="space-y-3">
            {practice.map((t) => (
              <li key={t.name} className="flex items-center justify-between gap-3 rounded-lg bg-canvas px-3.5 py-3">
                <div className="min-w-0"><p className="truncate text-sm font-medium">{t.name}</p><p className="text-xs text-muted">{className(t.classId)} · skor {t.score}</p></div>
                <UnderstandBadge score={t.score} />
              </li>
            ))}
          </ul>
        </Card>
        <Card title="Sudah dipahami" action={<span className="text-xs text-muted">{understood.length} topik</span>}>
          <ul className="space-y-3">
            {understood.map((t) => (
              <li key={t.name} className="flex items-center justify-between gap-3 rounded-lg bg-canvas px-3.5 py-3">
                <div className="flex min-w-0 items-center gap-3"><Check size={16} className="shrink-0 text-muted" /><div className="min-w-0"><p className="truncate text-sm font-medium">{t.name}</p><p className="text-xs text-muted">{className(t.classId)} · skor {t.score}</p></div></div>
                <UnderstandBadge score={t.score} />
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </>
  );
}
