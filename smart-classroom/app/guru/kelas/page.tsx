"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { Clock, Plus, Search, Users, GraduationCap } from "lucide-react";
import Modal, { Field } from "@/components/Modal";
import { EmptyState, PageHeader, ProgressBar } from "@/components/ui";
import { classes as seed, subjects, type ClassItem, type Subject } from "@/lib/data";

type Sort = "active" | "name" | "progress";

export default function KelasPage() {
  const [items, setItems] = useState<ClassItem[]>(seed);
  const [q, setQ] = useState("");
  const [subject, setSubject] = useState<"all" | Subject>("all");
  const [sort, setSort] = useState<Sort>("active");
  const [open, setOpen] = useState(false);

  const list = useMemo(() => {
    const r = items.filter((c) => (subject === "all" || c.subject === subject) && `${c.name} ${c.code}`.toLowerCase().includes(q.toLowerCase()));
    return r.sort((a, b) => (sort === "name" ? a.name.localeCompare(b.name) : sort === "progress" ? b.progress - a.progress : a.lastActive - b.lastActive));
  }, [items, q, subject, sort]);

  function create(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    // TODO: POST /api/kelas lalu simpan ke MySQL
    setItems((p) => [
      { id: `c${Date.now()}`, name: String(f.get("name")), code: String(f.get("code")).toUpperCase(), grade: Number(f.get("grade")), subject: f.get("subject") as Subject, students: 0, next: "Belum dijadwalkan", progress: 0, lastActive: -1 },
      ...p,
    ]);
    setOpen(false);
  }

  return (
    <>
      <PageHeader
        title="Kelas saya"
        description="Kelola kelas aktif dan pantau progres silabus setiap kelas."
        action={<button type="button" onClick={() => setOpen(true)} className="btn-primary"><Plus size={18} />Buat kelas</button>}
      />

      <div className="mb-5 flex flex-wrap gap-3">
        <div className="relative min-w-60 flex-1 sm:max-w-sm">
          <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Cari nama atau kode kelas" aria-label="Cari kelas" className="input pl-9" />
        </div>
        <select value={subject} onChange={(e) => setSubject(e.target.value as "all" | Subject)} aria-label="Filter mata pelajaran" className="input w-auto cursor-pointer">
          <option value="all">Semua mata pelajaran</option>
          {subjects.map((s) => <option key={s}>{s}</option>)}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value as Sort)} aria-label="Urutkan" className="input w-auto cursor-pointer">
          <option value="active">Terakhir aktif</option>
          <option value="name">Nama A–Z</option>
          <option value="progress">Progres tertinggi</option>
        </select>
      </div>

      {list.length === 0 ? (
        <div className="card">
          <EmptyState
            icon={<GraduationCap size={22} />}
            title="Kelas tidak ditemukan"
            description="Ubah kata kunci atau filter, atau buat kelas baru."
            action={<button type="button" onClick={() => setOpen(true)} className="btn-primary"><Plus size={18} />Buat kelas</button>}
          />
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {list.map((c) => (
            <article key={c.id} className="card flex flex-col overflow-hidden">
              <div className="h-1.5 bg-navy" aria-hidden />
              <div className="flex-1 p-5">
                <h2 className="text-lg font-semibold">{c.name}</h2>
                <p className="text-sm text-muted">Kelas {c.grade} · {c.code}</p>
                <span className="badge mt-3 bg-canvas text-muted">{c.subject}</span>

                <dl className="mt-4 space-y-2 text-sm text-muted">
                  <div className="flex items-center gap-2"><Users size={16} /><dt className="sr-only">Siswa</dt><dd>{c.students} siswa</dd></div>
                  <div className="flex items-center gap-2"><Clock size={16} /><dt className="sr-only">Sesi berikutnya</dt><dd>Berikutnya: {c.next}</dd></div>
                </dl>

                <div className="mt-5">
                  <div className="mb-1.5 flex justify-between text-xs">
                    <span className="text-muted">Progres silabus</span>
                    <span className="font-semibold tabular-nums">{c.progress}%</span>
                  </div>
                  <ProgressBar value={c.progress} label={`Progres silabus ${c.name}`} />
                </div>
              </div>
              <div className="flex gap-5 border-t border-line px-5 py-3">
                <Link href={`/guru/monitoring?kelas=${c.id}`} className="link">Lihat analitik</Link>
                <Link href="/guru/materi" className="link">Materi</Link>
              </div>
            </article>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Buat kelas baru">
        <form onSubmit={create} className="space-y-4">
          <Field label="Nama kelas"><input name="name" required placeholder="Contoh: Biologi XI-A" className="input" /></Field>
          <Field label="Kode kelas"><input name="code" required placeholder="Contoh: BIO-11A" className="input" /></Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Tingkat"><select name="grade" className="input cursor-pointer"><option>10</option><option>11</option><option>12</option></select></Field>
            <Field label="Mata pelajaran"><select name="subject" className="input cursor-pointer">{subjects.map((s) => <option key={s}>{s}</option>)}</select></Field>
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Batal</button>
            <button type="submit" className="btn-primary">Simpan kelas</button>
          </div>
        </form>
      </Modal>
    </>
  );
}
