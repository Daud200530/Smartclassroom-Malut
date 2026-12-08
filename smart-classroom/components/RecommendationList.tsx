"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { BookOpen, Check, ClipboardList, Lightbulb, Sparkles } from "lucide-react";
import FilterChips from "@/components/Chips";
import { EmptyState } from "@/components/ui";
import type { Rec } from "@/lib/student-data";

const icons: Record<string, typeof BookOpen> = { Materi: BookOpen, Latihan: ClipboardList, Aktivitas: Lightbulb };

export default function RecommendationList({ items, doneLabel }: { items: Rec[]; doneLabel: string }) {
  const [type, setType] = useState("all");
  const [done, setDone] = useState<Set<string>>(new Set()); // TODO: simpan status ke MySQL
  const options = useMemo(() => [{ key: "all", label: "Semua" }, ...Array.from(new Set(items.map((i) => i.type))).map((t) => ({ key: t, label: t }))], [items]);
  const list = items.filter((i) => type === "all" || i.type === type);
  const toggle = (id: string) => setDone((s) => { const n = new Set(s); n.has(id) ? n.delete(id) : n.add(id); return n; });

  return (
    <>
      <div className="mb-4"><FilterChips label="Filter jenis" options={options} value={type} onChange={setType} /></div>
      {list.length === 0 ? (
        <div className="card"><EmptyState icon={<Sparkles size={22} />} title="Belum ada rekomendasi" description="Rekomendasi muncul setelah ada hasil kuis." /></div>
      ) : (
        <ul className="space-y-3">
          {list.map((r) => {
            const Icon = icons[r.type] ?? Sparkles;
            const isDone = done.has(r.id);
            return (
              <li key={r.id} className={`card flex flex-wrap items-center gap-4 p-4 ${isDone ? "opacity-60" : ""}`}>
                <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-canvas text-muted"><Icon size={18} strokeWidth={1.75} /></span>
                <div className="min-w-0 flex-1">
                  <p className="font-medium">{r.title}</p>
                  <p className="mt-0.5 text-sm text-muted">{r.reason}</p>
                  <p className="mt-1 text-xs text-muted">{r.type} · {r.meta}</p>
                </div>
                <div className="flex gap-2">
                  {r.href && <Link href={r.href} className="btn-secondary">Mulai</Link>}
                  <button type="button" onClick={() => toggle(r.id)} aria-pressed={isDone} className="btn-secondary">
                    {isDone && <Check size={16} />}{isDone ? "Selesai" : doneLabel}
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </>
  );
}
