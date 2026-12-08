"use client";

import { useMemo, useState } from "react";
import { ChevronLeft, ChevronRight, FileText, HardDrive, Info, LayoutGrid, Library, List, Search, Share2, Sparkles, Trash2, Upload, Clock } from "lucide-react";
import Modal, { Field } from "@/components/Modal";
import AiBadge from "@/components/guru/AiBadge";
import MaterialIcon from "@/components/guru/MaterialIcon";
import { Badge, EmptyState, PageHeader, StatCard } from "@/components/ui";
import { canProcessWithAi, courseOptions, fmtDate, fmtSize, formatOf, materialTypes, materials as seed, type AiStatus, type Material, type MaterialType } from "@/lib/data";

type Sort = "updated" | "title" | "size";
const PAGE_SIZE = 6;
const STORAGE_LIMIT_MB = 10 * 1024;
const ACCEPT = ".pdf,.docx,.pptx,.mp4"; // jadikan ".pdf" saja bila non-PDF tidak boleh diunggah sama sekali

export default function MateriPage() {
  const [items, setItems] = useState<Material[]>(seed);
  const [q, setQ] = useState("");
  const [type, setType] = useState<"all" | MaterialType>("all");
  const [course, setCourse] = useState("all");
  const [ai, setAi] = useState<"all" | AiStatus>("all");
  const [sort, setSort] = useState<Sort>("updated");
  const [view, setView] = useState<"list" | "grid">("list");
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [open, setOpen] = useState(false);
  const [picked, setPicked] = useState<File | null>(null);

  const pickedFormat = picked ? formatOf(picked.name) : null;

  const filtered = useMemo(() => {
    const r = items.filter((m) => (type === "all" || m.type === type) && (course === "all" || m.course === course) && (ai === "all" || m.ai === ai) && `${m.title} ${m.type} ${m.course}`.toLowerCase().includes(q.toLowerCase()));
    return r.sort((a, b) => (sort === "title" ? a.title.localeCompare(b.title) : sort === "size" ? b.sizeMB - a.sizeMB : b.updated.localeCompare(a.updated)));
  }, [items, q, type, course, ai, sort]);

  const pages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const current = Math.min(page, pages);
  const rows = filtered.slice((current - 1) * PAGE_SIZE, current * PAGE_SIZE);
  const used = items.reduce((s, m) => s + m.sizeMB, 0);

  const resetPage = () => setPage(1);
  const closeUpload = () => { setOpen(false); setPicked(null); };
  const toggleShare = (id: string) => setItems((p) => p.map((m) => (m.id === id ? { ...m, shared: !m.shared } : m))); // TODO: PATCH /api/materi/:id
  const remove = (ids: string[]) => {
    if (!confirm(`Hapus ${ids.length} materi? Tindakan ini tidak dapat dibatalkan.`)) return;
    setItems((p) => p.filter((m) => !ids.includes(m.id)));
    setSelected(new Set());
  };
  const toggleOne = (id: string) => setSelected((s) => { const n = new Set(s); n.has(id) ? n.delete(id) : n.add(id); return n; });
  const allOnPage = rows.length > 0 && rows.every((m) => selected.has(m.id));
  const toggleAll = () => setSelected((s) => { const n = new Set(s); rows.forEach((m) => (allOnPage ? n.delete(m.id) : n.add(m.id))); return n; });

  function upload(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const file = f.get("file") as File;
    const format = formatOf(file.name);
    if (!format) return;
    const id = `m${Date.now()}`;
    const status: AiStatus = canProcessWithAi(format) ? "proses" : "tidak";
    // TODO: upload file ke storage + simpan metadata ke MySQL. Untuk PDF: antrekan job AI (ringkasan, konsep kunci, flashcard, kuis).
    setItems((p) => [{ id, title: String(f.get("title")), meta: format, format, type: f.get("type") as MaterialType, course: String(f.get("course")), updated: new Date().toISOString().slice(0, 10), sizeMB: Math.max(file.size / 1048576, 0.01), shared: false, ai: status }, ...p]);
    // Simulasi selesai diproses. TODO: ganti dengan polling/webhook status job AI.
    if (status === "proses") setTimeout(() => setItems((p) => p.map((m) => (m.id === id ? { ...m, ai: "siap" } : m))), 4000);
    closeUpload();
    resetPage();
  }

  const ShareBtn = ({ m }: { m: Material }) => (
    <button type="button" onClick={() => toggleShare(m.id)} aria-pressed={m.shared} aria-label={m.shared ? `Batalkan berbagi ${m.title}` : `Bagikan ${m.title} ke kelas`} title={m.shared ? "Batalkan berbagi" : "Bagikan ke kelas"} className={`btn-icon ${m.shared ? "bg-canvas text-ink" : ""}`}>
      <Share2 size={17} strokeWidth={1.75} />
    </button>
  );
  const DelBtn = ({ m }: { m: Material }) => (
    <button type="button" onClick={() => remove([m.id])} aria-label={`Hapus ${m.title}`} title="Hapus" className="btn-icon hover:text-danger-ink"><Trash2 size={17} strokeWidth={1.75} /></button>
  );

  return (
    <>
      <PageHeader
        title="Materi"
        description="Kelola materi, bagikan ke kelas, dan siapkan bahan ajar."
        action={<button type="button" onClick={() => setOpen(true)} className="btn-primary"><Upload size={18} />Unggah materi</button>}
      />

      <p className="mb-5 flex items-start gap-2 text-sm text-muted"><Info size={16} className="mt-0.5 shrink-0" />Hanya file PDF yang diproses AI menjadi ringkasan, konsep kunci, flashcard, dan kuis. Video, slide, dan DOCX tersimpan sebagai lampiran tanpa pemrosesan AI.</p>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total materi" value={items.length} hint={`${items.filter((m) => m.ai !== "tidak").length} diproses AI`} icon={<Library size={20} strokeWidth={1.75} />} />
        <StatCard label="Dibagikan ke kelas" value={items.filter((m) => m.shared).length} hint="Terlihat oleh siswa" icon={<Share2 size={20} strokeWidth={1.75} />} />
        <StatCard label="Penyimpanan terpakai" value={fmtSize(used)} hint={`dari ${STORAGE_LIMIT_MB / 1024} GB`} icon={<HardDrive size={20} strokeWidth={1.75} />} />
        <StatCard label="Perlu direview" value={items.filter((m) => m.needsReview).length} hint="Sudah lama tidak diperbarui" icon={<Clock size={20} strokeWidth={1.75} />} />
      </div>

      <div className="mb-4 mt-6 flex flex-wrap items-center gap-3">
        <div className="relative min-w-60 flex-1">
          <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-muted" />
          <input value={q} onChange={(e) => { setQ(e.target.value); resetPage(); }} placeholder="Cari judul, jenis, atau kelas" aria-label="Cari materi" className="input pl-9" />
        </div>
        <select value={type} onChange={(e) => { setType(e.target.value as "all" | MaterialType); resetPage(); }} aria-label="Filter jenis" className="input w-auto cursor-pointer">
          <option value="all">Semua jenis</option>
          {materialTypes.map((t) => <option key={t}>{t}</option>)}
        </select>
        <select value={course} onChange={(e) => { setCourse(e.target.value); resetPage(); }} aria-label="Filter kelas" className="input w-auto cursor-pointer">
          <option value="all">Semua kelas</option>
          {courseOptions.slice(1).map((c) => <option key={c}>{c}</option>)}
          <option>Semua kelas</option>
        </select>
        <select value={ai} onChange={(e) => { setAi(e.target.value as "all" | AiStatus); resetPage(); }} aria-label="Filter status AI" className="input w-auto cursor-pointer">
          <option value="all">Semua status AI</option>
          <option value="siap">AI siap</option>
          <option value="proses">Memproses</option>
          <option value="tidak">Tanpa AI</option>
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value as Sort)} aria-label="Urutkan" className="input w-auto cursor-pointer">
          <option value="updated">Terakhir diperbarui</option>
          <option value="title">Judul A–Z</option>
          <option value="size">Ukuran terbesar</option>
        </select>
        <div className="flex rounded-lg border border-line bg-white p-1" role="group" aria-label="Tampilan">
          {([["list", List, "Tampilan daftar"], ["grid", LayoutGrid, "Tampilan kartu"]] as const).map(([v, Icon, label]) => (
            <button key={v} type="button" onClick={() => setView(v)} aria-pressed={view === v} aria-label={label} className={`flex size-8 cursor-pointer items-center justify-center rounded-md ${view === v ? "bg-navy text-white" : "text-muted hover:bg-canvas"}`}>
              <Icon size={16} />
            </button>
          ))}
        </div>
      </div>

      {selected.size > 0 && (
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3 rounded-lg bg-navy px-4 py-2.5 text-sm text-white">
          <span>{selected.size} materi dipilih</span>
          <div className="flex gap-2">
            <button type="button" onClick={() => { setItems((p) => p.map((m) => (selected.has(m.id) ? { ...m, shared: true } : m))); setSelected(new Set()); }} className="cursor-pointer rounded-md bg-white/15 px-3 py-1.5 hover:bg-white/25">Bagikan</button>
            <button type="button" onClick={() => remove([...selected])} className="cursor-pointer rounded-md bg-white/15 px-3 py-1.5 hover:bg-white/25">Hapus</button>
            <button type="button" onClick={() => setSelected(new Set())} className="cursor-pointer rounded-md px-3 py-1.5 hover:bg-white/15">Batal</button>
          </div>
        </div>
      )}

      <div className="card overflow-hidden">
        {filtered.length === 0 ? (
          <EmptyState icon={<FileText size={22} />} title="Materi tidak ditemukan" description="Ubah pencarian atau filter, atau unggah materi baru." action={<button type="button" onClick={() => setOpen(true)} className="btn-primary"><Upload size={18} />Unggah materi</button>} />
        ) : view === "list" ? (
          <div className="overflow-x-auto">
            <table className="w-full min-w-190 text-left text-sm">
              <thead className="border-b border-line bg-canvas/60 text-xs text-muted">
                <tr>
                  <th className="w-12 py-3 pl-4"><input type="checkbox" checked={allOnPage} onChange={toggleAll} aria-label="Pilih semua di halaman ini" className="size-4 cursor-pointer accent-navy" /></th>
                  <th className="py-3 font-medium">Nama</th><th className="py-3 font-medium">Jenis</th><th className="py-3 font-medium">Kelas</th><th className="py-3 font-medium">Pemrosesan AI</th><th className="py-3 font-medium">Diperbarui</th><th className="py-3 pr-4 text-right font-medium">Aksi</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {rows.map((m) => (
                  <tr key={m.id} className={selected.has(m.id) ? "bg-canvas" : ""}>
                    <td className="py-3 pl-4"><input type="checkbox" checked={selected.has(m.id)} onChange={() => toggleOne(m.id)} aria-label={`Pilih ${m.title}`} className="size-4 cursor-pointer accent-navy" /></td>
                    <td className="py-3 pr-4">
                      <div className="flex items-center gap-3">
                        <MaterialIcon type={m.type} />
                        <div>
                          <p className="font-medium">{m.title} {m.shared && <span className="ml-1.5 align-middle"><Badge tone="success">Dibagikan</Badge></span>}</p>
                          <p className="text-xs text-muted">{m.meta}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-3 pr-4 text-muted">{m.type}</td>
                    <td className="py-3 pr-4 text-muted">{m.course}</td>
                    <td className="py-3 pr-4"><AiBadge status={m.ai} /></td>
                    <td className="py-3 pr-4"><p>{fmtDate(m.updated)}</p><p className="text-xs text-muted">{fmtSize(m.sizeMB)}</p></td>
                    <td className="py-3 pr-4"><div className="flex justify-end gap-1"><ShareBtn m={m} /><DelBtn m={m} /></div></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <ul className="grid gap-4 p-4 sm:grid-cols-2 xl:grid-cols-3">
            {rows.map((m) => (
              <li key={m.id} className="rounded-lg border border-line p-4">
                <div className="flex items-start gap-3">
                  <MaterialIcon type={m.type} />
                  <div className="min-w-0 flex-1"><p className="font-medium leading-snug">{m.title}</p><p className="text-xs text-muted">{m.meta}</p></div>
                </div>
                <p className="mt-3 text-xs text-muted">{m.type} · {m.course}</p>
                <div className="mt-2 flex flex-wrap gap-1.5"><AiBadge status={m.ai} />{m.shared && <Badge tone="success">Dibagikan</Badge>}</div>
                <div className="mt-3 flex items-center justify-between">
                  <span className="text-xs text-muted">{fmtDate(m.updated)} · {fmtSize(m.sizeMB)}</span>
                  <div className="flex gap-1"><ShareBtn m={m} /><DelBtn m={m} /></div>
                </div>
              </li>
            ))}
          </ul>
        )}

        {filtered.length > 0 && (
          <div className="flex items-center justify-between border-t border-line px-4 py-3 text-xs text-muted">
            <span>Menampilkan {(current - 1) * PAGE_SIZE + 1}–{(current - 1) * PAGE_SIZE + rows.length} dari {filtered.length} materi</span>
            <div className="flex items-center gap-1">
              <button type="button" onClick={() => setPage(current - 1)} disabled={current === 1} aria-label="Halaman sebelumnya" className="btn-icon disabled:cursor-not-allowed disabled:opacity-40"><ChevronLeft size={16} /></button>
              <span>{current} / {pages}</span>
              <button type="button" onClick={() => setPage(current + 1)} disabled={current === pages} aria-label="Halaman berikutnya" className="btn-icon disabled:cursor-not-allowed disabled:opacity-40"><ChevronRight size={16} /></button>
            </div>
          </div>
        )}
      </div>

      <Modal open={open} onClose={closeUpload} title="Unggah materi">
        <form onSubmit={upload} className="space-y-4">
          <Field label="Judul materi"><input name="title" required className="input" placeholder="Contoh: Ringkasan Bab 3 Genetika" /></Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Jenis"><select name="type" className="input cursor-pointer">{materialTypes.map((t) => <option key={t}>{t}</option>)}</select></Field>
            <Field label="Kelas"><select name="course" className="input cursor-pointer">{courseOptions.map((c) => <option key={c}>{c}</option>)}</select></Field>
          </div>
          <Field label="File">
            <input name="file" type="file" required accept={ACCEPT} onChange={(e) => setPicked(e.target.files?.[0] ?? null)} className="input cursor-pointer file:mr-3 file:cursor-pointer file:rounded-md file:border-0 file:bg-canvas file:px-3 file:py-1.5 file:text-sm file:font-medium" />
          </Field>

          <div className="flex items-start gap-2.5 rounded-lg bg-canvas px-3.5 py-3 text-sm" role="status">
            {!picked ? (
              <><Info size={17} className="mt-0.5 shrink-0 text-muted" /><p className="text-muted">AI hanya memproses file <span className="font-medium text-ink">PDF</span>. Format lain (DOCX, PPTX, MP4) tersimpan sebagai lampiran.</p></>
            ) : !pickedFormat ? (
              <><Info size={17} className="mt-0.5 shrink-0 text-danger-ink" /><p className="text-danger-ink">Format file tidak didukung. Gunakan PDF, DOCX, PPTX, atau MP4.</p></>
            ) : canProcessWithAi(pickedFormat) ? (
              <><Sparkles size={17} className="mt-0.5 shrink-0 text-muted" /><p>File PDF ini akan diproses AI menjadi ringkasan, konsep kunci, flashcard, dan kuis. PDF berbasis teks (bukan hasil scan) memberi hasil terbaik.</p></>
            ) : (
              <><Info size={17} className="mt-0.5 shrink-0 text-muted" /><p>File {pickedFormat} hanya disimpan dan dibagikan sebagai lampiran, <span className="font-medium">tanpa pemrosesan AI</span>. Unggah versi PDF jika ingin ringkasan, flashcard, dan kuis.</p></>
            )}
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={closeUpload} className="btn-secondary">Batal</button>
            <button type="submit" disabled={!!picked && !pickedFormat} className="btn-primary">Unggah</button>
          </div>
        </form>
      </Modal>
    </>
  );
}
