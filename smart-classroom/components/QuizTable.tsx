import { UnderstandBadge } from "@/components/ui";
import { className, fmtDate } from "@/lib/data";
import { quizScore, type Quiz } from "@/lib/student-data";

export default function QuizTable({ rows }: { rows: Quiz[] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-150 text-left text-sm">
        <thead className="border-b border-line bg-canvas/60 text-xs text-muted">
          <tr><th className="py-3 pl-5 font-medium">Kuis</th><th className="py-3 font-medium">Mata pelajaran</th><th className="py-3 font-medium">Tanggal</th><th className="py-3 font-medium">Benar</th><th className="py-3 font-medium">Skor</th><th className="py-3 pr-5 font-medium">Pemahaman</th></tr>
        </thead>
        <tbody className="divide-y divide-line">
          {rows.map((q) => (
            <tr key={q.id}>
              <td className="py-3 pl-5 pr-4"><p className="font-medium">{q.title}</p><p className="text-xs text-muted">{q.topic}</p></td>
              <td className="py-3 pr-4 text-muted">{className(q.classId)}</td>
              <td className="py-3 pr-4 text-muted">{fmtDate(q.date)}</td>
              <td className="py-3 pr-4 text-muted tabular-nums">{q.correct}/{q.total}</td>
              <td className="py-3 pr-4 font-semibold tabular-nums">{quizScore(q)}</td>
              <td className="py-3 pr-5"><UnderstandBadge score={quizScore(q)} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
