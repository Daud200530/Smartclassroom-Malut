"use client";

import { useState } from "react";
import { Check } from "lucide-react";
import { Card, PageHeader } from "@/components/ui";
import { Field } from "@/components/Modal";
import { fmtDate } from "@/lib/data";
import { lessons } from "@/lib/lessons";

const ratings = ["Sangat sulit", "Sulit", "Cukup", "Paham", "Sangat paham"];
const difficulties = ["Penjelasan kurang jelas", "Terlalu cepat", "Soal terlalu sulit", "Kurang contoh", "Istilah asing"];

type Entry = { id: string; lesson: string; rating: number; tags: string[]; note: string; date: string };
const seed: Entry[] = [
  { id: "f1", lesson: "Mitosis: Tahapan Pembelahan Sel", rating: 4, tags: [], note: "", date: "2026-10-03" },
  { id: "f2", lesson: "Persilangan Monohibrid & Punnett Square", rating: 2, tags: ["Kurang contoh"], note: "Saya bingung menentukan kotak Punnett untuk Aa × Aa.", date: "2026-11-13" },
];

export default function UmpanBalik() {
  const [lesson, setLesson] = useState(lessons[0].title);
  const [rating, setRating] = useState(0);
  const [tags, setTags] = useState<string[]>([]);
  const [note, setNote] = useState("");
  const [history, setHistory] = useState<Entry[]>(seed);
  const [sent, setSent] = useState(false);

  const toggleTag = (t: string) => setTags((p) => (p.includes(t) ? p.filter((x) => x !== t) : [...p, t]));

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!rating) return;
    // TODO: POST /api/feedback — dipakai AI untuk menyusun rekomendasi & ditampilkan ke guru
    setHistory((h) => [{ id: `f${Date.now()}`, lesson, rating, tags, note, date: new Date().toISOString().slice(0, 10) }, ...h]);
    setRating(0); setTags([]); setNote(""); setSent(true);
  }

  return (
    <>
      <PageHeader title="Umpan balik" description="Beri tahu seberapa paham kamu dan bagian mana yang sulit. Masukanmu membantu AI dan gurumu menyiapkan bantuan yang tepat." />
      <div className="grid gap-6 lg:grid-cols-5">
        <form onSubmit={submit} className="card space-y-5 p-5 lg:col-span-3">
          <Field label="Materi">
            <select value={lesson} onChange={(e) => setLesson(e.target.value)} className="input cursor-pointer">{lessons.map((l) => <option key={l.id}>{l.title}</option>)}</select>
          </Field>

          <div role="radiogroup" aria-label="Rating pemahaman">
            <p className="mb-1.5 text-sm font-medium">Seberapa paham kamu?</p>
            <div className="grid grid-cols-5 gap-2">
              {ratings.map((r, i) => (
                <button key={r} type="button" role="radio" aria-checked={rating === i + 1} onClick={() => { setRating(i + 1); setSent(false); }}
                  className={`cursor-pointer rounded-lg border px-1 py-2.5 text-center transition-colors ${rating === i + 1 ? "border-navy bg-navy text-white" : "border-line hover:bg-canvas"}`}>
                  <span className="block text-base font-semibold">{i + 1}</span>
                  <span className="block text-[11px] leading-tight opacity-80">{r}</span>
                </button>
              ))}
            </div>
          </div>

          <div role="group" aria-label="Kesulitan">
            <p className="mb-1.5 text-sm font-medium">Kesulitan yang dialami <span className="font-normal text-muted">(opsional)</span></p>
            <div className="flex flex-wrap gap-2">
              {difficulties.map((t) => (
                <button key={t} type="button" aria-pressed={tags.includes(t)} onClick={() => toggleTag(t)}
                  className={`cursor-pointer rounded-full border px-3 py-1.5 text-xs font-medium transition-colors ${tags.includes(t) ? "border-navy bg-navy text-white" : "border-line hover:bg-canvas"}`}>{t}</button>
              ))}
            </div>
          </div>

          <Field label="Ceritakan lebih detail (opsional)"><textarea value={note} onChange={(e) => setNote(e.target.value)} rows={4} className="input" placeholder="Bagian mana yang sulit dipahami?" /></Field>

          <div className="flex items-center gap-4">
            <button type="submit" disabled={!rating} className="btn-primary">Kirim umpan balik</button>
            {!rating && <span className="text-xs text-muted">Pilih rating dulu</span>}
            {sent && <span className="flex items-center gap-1.5 text-sm text-success-ink" role="status"><Check size={16} />Terkirim, terima kasih!</span>}
          </div>
        </form>

        <Card title="Riwayat umpan balik" className="lg:col-span-2">
          <ul className="space-y-3">
            {history.map((h) => (
              <li key={h.id} className="rounded-lg border border-line p-3.5">
                <p className="text-sm font-medium">{h.lesson}</p>
                <p className="mt-0.5 text-xs text-muted">{ratings[h.rating - 1]} ({h.rating}/5) · {fmtDate(h.date)}</p>
                {h.tags.length > 0 && <p className="mt-2 text-xs text-muted">Kesulitan: {h.tags.join(", ")}</p>}
                {h.note && <p className="mt-1 text-sm">{h.note}</p>}
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </>
  );
}
