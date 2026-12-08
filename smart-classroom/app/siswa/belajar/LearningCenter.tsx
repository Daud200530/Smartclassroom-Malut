"use client";

import { useState } from "react";
import { Check, ChevronLeft, ChevronRight, RotateCcw, X } from "lucide-react";
import { Card, PageHeader } from "@/components/ui";
import MaterialIcon from "@/components/guru/MaterialIcon";
import { className } from "@/lib/data";
import { lessons, type Lesson } from "@/lib/lessons";
import { TEACHER } from "@/lib/student-data";

const tabs = [["ringkasan", "Ringkasan"], ["konsep", "Konsep kunci"], ["flashcard", "Flashcard"], ["kuis", "Kuis"], ["guru", "Materi guru"]] as const;
type Tab = (typeof tabs)[number][0];

export default function LearningCenter({ initialId }: { initialId: string }) {
  const [id, setId] = useState(initialId);
  const lesson = lessons.find((l) => l.id === id)!;
  return (
    <>
      <PageHeader title="Pusat belajar" description="Pelajari ringkasan, konsep kunci, flashcard, dan kuis yang disiapkan AI dari materi gurumu." />
      <div className="grid gap-6 lg:grid-cols-4">
        <div className="lg:col-span-1">
          <Card title="Materi">
            <ul className="space-y-2">
              {lessons.map((l) => (
                <li key={l.id}>
                  <button type="button" onClick={() => setId(l.id)} aria-current={l.id === id} className={`w-full cursor-pointer rounded-lg border px-3 py-2.5 text-left transition-colors ${l.id === id ? "border-navy bg-canvas" : "border-line hover:bg-canvas"}`}>
                    <p className="text-sm font-medium leading-snug">{l.title}</p>
                    <p className="mt-0.5 text-xs text-muted">{className(l.classId)}</p>
                  </button>
                </li>
              ))}
            </ul>
          </Card>
        </div>
        <div className="lg:col-span-3"><LessonView key={lesson.id} lesson={lesson} /></div>
      </div>
    </>
  );
}

function LessonView({ lesson }: { lesson: Lesson }) {
  const [tab, setTab] = useState<Tab>("ringkasan");
  return (
    <div className="card">
      <div className="border-b border-line px-5 pt-5">
        <h2 className="text-lg font-semibold">{lesson.title}</h2>
        <p className="text-sm text-muted">{className(lesson.classId)} · {lesson.topic}</p>
        <div role="tablist" aria-label="Konten belajar" className="-mb-px mt-4 flex gap-5 overflow-x-auto">
          {tabs.map(([k, label]) => (
            <button key={k} type="button" role="tab" aria-selected={tab === k} onClick={() => setTab(k)}
              className={`cursor-pointer whitespace-nowrap border-b-2 pb-3 text-sm transition-colors ${tab === k ? "border-navy font-medium text-ink" : "border-transparent text-muted hover:text-ink"}`}>{label}</button>
          ))}
        </div>
      </div>
      <div className="p-5" role="tabpanel">
        {tab === "ringkasan" && <div className="space-y-3 text-[15px] leading-relaxed">{lesson.summary.map((p, i) => <p key={i}>{p}</p>)}</div>}
        {tab === "konsep" && (
          <dl className="grid gap-3 sm:grid-cols-2">
            {lesson.concepts.map((c) => <div key={c.term} className="rounded-lg bg-canvas p-4"><dt className="font-medium">{c.term}</dt><dd className="mt-1 text-sm text-muted">{c.def}</dd></div>)}
          </dl>
        )}
        {tab === "flashcard" && <Flashcards cards={lesson.flashcards} />}
        {tab === "kuis" && <Quiz questions={lesson.quiz} />}
        {tab === "guru" && (
          <div className="flex items-center gap-3 rounded-lg border border-line p-4">
            <MaterialIcon type="Bacaan" />
            <div><p className="text-sm font-medium">{lesson.file.title}</p><p className="text-xs text-muted">{lesson.file.meta} · dibagikan oleh {TEACHER}</p></div>
          </div>
        )}
      </div>
    </div>
  );
}

function Flashcards({ cards }: { cards: Lesson["flashcards"] }) {
  const [i, setI] = useState(0);
  const [flip, setFlip] = useState(false);
  const go = (n: number) => { setI(n); setFlip(false); };
  return (
    <div>
      <button type="button" onClick={() => setFlip(!flip)} aria-label="Balik kartu" className="flex min-h-48 w-full cursor-pointer flex-col items-center justify-center rounded-xl border border-line bg-canvas p-8 text-center transition-colors hover:border-navy">
        <span className="mb-3 text-xs font-medium text-muted">{flip ? "Jawaban" : "Pertanyaan"}</span>
        <span className="text-lg font-medium">{flip ? cards[i].a : cards[i].q}</span>
        <span className="mt-4 text-xs text-muted">Klik kartu untuk membalik</span>
      </button>
      <div className="mt-4 flex items-center justify-between">
        <button type="button" onClick={() => go(i - 1)} disabled={i === 0} className="btn-secondary"><ChevronLeft size={16} />Sebelumnya</button>
        <span className="text-sm text-muted">{i + 1} / {cards.length}</span>
        <button type="button" onClick={() => go(i + 1)} disabled={i === cards.length - 1} className="btn-secondary">Berikutnya<ChevronRight size={16} /></button>
      </div>
    </div>
  );
}

function Quiz({ questions }: { questions: Lesson["quiz"] }) {
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const finished = Object.keys(answers).length === questions.length;
  const score = questions.reduce((s, q, i) => s + (answers[i] === q.answer ? 1 : 0), 0);

  return (
    <div className="space-y-6">
      {questions.map((q, qi) => {
        const picked = answers[qi];
        const answered = picked !== undefined;
        return (
          <fieldset key={qi}>
            <legend className="mb-3 text-sm font-medium">{qi + 1}. {q.q}</legend>
            <div className="space-y-2">
              {q.options.map((o, oi) => {
                const correct = answered && oi === q.answer;
                const wrong = answered && oi === picked && oi !== q.answer;
                return (
                  <button key={oi} type="button" disabled={answered} onClick={() => setAnswers((a) => ({ ...a, [qi]: oi }))}
                    className={`flex w-full cursor-pointer items-center justify-between gap-3 rounded-lg border px-4 py-2.5 text-left text-sm transition-colors disabled:cursor-default ${correct ? "border-success bg-success-soft text-success-ink" : wrong ? "border-danger bg-danger-soft text-danger-ink" : "border-line hover:bg-canvas disabled:hover:bg-white"}`}>
                    {o}{correct && <Check size={16} />}{wrong && <X size={16} />}
                  </button>
                );
              })}
            </div>
            {answered && <p className="mt-2 text-sm text-muted">Pembahasan: {q.why}</p>}
          </fieldset>
        );
      })}
      {finished && (
        // TODO: POST skor ke /api/kuis supaya muncul di Progres Saya, Monitoring guru, dan Hasil Kuis orang tua
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-canvas p-4" role="status">
          <p className="font-medium">Skor kamu: {score} / {questions.length}</p>
          <button type="button" onClick={() => setAnswers({})} className="btn-secondary"><RotateCcw size={16} />Ulangi kuis</button>
        </div>
      )}
    </div>
  );
}
