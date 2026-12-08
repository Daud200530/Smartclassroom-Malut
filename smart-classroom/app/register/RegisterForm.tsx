"use client";

import Link from "next/link";
import { useState } from "react";
import { BookOpen, Check, ChevronRight, CircleCheck, GraduationCap, Loader2, Users } from "lucide-react";
import AuthShell from "@/components/auth/AuthShell";
import AuthField, { isEmail, pwRules } from "@/components/auth/AuthField";

export type Role = "siswa" | "guru" | "orang-tua";
const roles = [
  { key: "siswa" as Role, label: "Siswa", desc: "Belajar dengan ringkasan, flashcard, dan kuis dari materi guru.", icon: GraduationCap },
  { key: "guru" as Role, label: "Guru", desc: "Unggah materi, pantau kelas, dan catat absensi.", icon: Users },
  { key: "orang-tua" as Role, label: "Orang tua", desc: "Pantau nilai, kehadiran, dan rekomendasi belajar anak.", icon: BookOpen },
];
const extra: Record<Role, { label: string; placeholder: string; hint: string }> = {
  siswa: { label: "NIS", placeholder: "Contoh: 2024-1187", hint: "Nomor induk siswa dari sekolah." },
  guru: { label: "NIP / ID guru", placeholder: "Masukkan NIP atau ID guru", hint: "Digunakan sekolah untuk memverifikasi akun guru." },
  "orang-tua": { label: "NIS anak", placeholder: "Contoh: 2024-1187", hint: "Untuk menghubungkan akun dengan anak Anda. Data akan dicocokkan dengan sekolah." },
};

export default function RegisterForm({ initialRole }: { initialRole: Role | null }) {
  const [role, setRole] = useState<Role | null>(initialRole);
  const [step, setStep] = useState<1 | 2>(initialRole ? 2 : 1);
  const [f, setF] = useState({ name: "", email: "", ident: "", password: "", confirm: "" });
  const [terms, setTerms] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);
  const set = (k: keyof typeof f) => (v: string) => setF((p) => ({ ...p, [k]: v }));
  const rules = pwRules(f.password);
  const current = roles.find((r) => r.key === role);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!role) return;
    const n: Record<string, string> = {};
    if (!f.name.trim()) n.name = "Nama lengkap wajib diisi";
    if (!f.email) n.email = "Email wajib diisi"; else if (!isEmail(f.email)) n.email = "Format email tidak valid";
    if (!f.ident.trim()) n.ident = `${extra[role].label} wajib diisi`;
    if (!f.password) n.password = "Kata sandi wajib diisi"; else if (rules.some((r) => !r.ok)) n.password = "Kata sandi belum memenuhi syarat";
    if (f.confirm !== f.password) n.confirm = "Konfirmasi kata sandi tidak sama";
    if (!terms) n.terms = "Anda perlu menyetujui syarat penggunaan";
    setErrors(n);
    if (Object.keys(n).length) return;

    setLoading(true);
    // TODO: POST /api/auth/register { role, ...f } lalu simpan ke MySQL (hash kata sandi di server)
    await new Promise((r) => setTimeout(r, 600));
    setLoading(false);
    setDone(true);
  }

  if (done) {
    return (
      <AuthShell title="Akun berhasil dibuat" subtitle="Satu langkah lagi sebelum mulai.">
        <div className="flex items-start gap-3 rounded-lg bg-success-soft p-4 text-sm text-success-ink" role="status">
          <CircleCheck size={20} className="mt-0.5 shrink-0" />
          <p>Selamat datang, <span className="font-medium">{f.name}</span>. Silakan masuk dengan email dan kata sandi yang baru dibuat.</p>
        </div>
        <Link href="/login" className="btn-primary mt-6 w-full">Lanjut ke halaman masuk</Link>
      </AuthShell>
    );
  }

  const progress = (
    <div className="mb-6" aria-label={`Langkah ${step} dari 2`}>
      <div className="flex gap-2"><span className="h-1 flex-1 rounded-full bg-navy" /><span className={`h-1 flex-1 rounded-full ${step === 2 ? "bg-navy" : "bg-line"}`} /></div>
      <p className="mt-2 text-xs text-muted">Langkah {step} dari 2</p>
    </div>
  );

  if (step === 1) {
    return (
      <AuthShell active="register" title="Buat akun Learnly" subtitle="Pilih peran Anda di sekolah.">
        {progress}
        <div role="radiogroup" aria-label="Daftar sebagai" className="space-y-3">
          {roles.map(({ key, label, desc, icon: Icon }) => (
            <button key={key} type="button" role="radio" aria-checked={role === key} onClick={() => setRole(key)}
              className={`flex w-full cursor-pointer items-center gap-4 rounded-xl border p-4 text-left transition-colors ${role === key ? "border-navy bg-canvas" : "border-line hover:bg-canvas"}`}>
              <span className={`flex size-11 shrink-0 items-center justify-center rounded-lg ${role === key ? "bg-navy text-white" : "bg-canvas text-muted"}`}><Icon size={20} strokeWidth={1.75} /></span>
              <span className="flex-1"><span className="block font-medium">{label}</span><span className="block text-sm text-muted">{desc}</span></span>
              <span className={`flex size-5 shrink-0 items-center justify-center rounded-full border ${role === key ? "border-navy bg-navy text-white" : "border-line"}`}>{role === key && <Check size={12} />}</span>
            </button>
          ))}
        </div>
        <button type="button" disabled={!role} onClick={() => setStep(2)} className="btn-primary mt-6 w-full">Lanjutkan<ChevronRight size={16} /></button>
        <p className="mt-5 text-center text-sm text-muted">Sudah punya akun? <Link href="/login" className="link">Masuk</Link></p>
      </AuthShell>
    );
  }

  return (
    <AuthShell active="register" title="Lengkapi data akun" subtitle="Gunakan data yang sesuai dengan catatan sekolah.">
      {progress}
      <form onSubmit={submit} noValidate className="space-y-5">
        <div className="flex items-center justify-between rounded-lg bg-canvas px-3.5 py-2.5 text-sm">
          <span className="flex items-center gap-2">{current && <current.icon size={16} className="text-muted" />}Mendaftar sebagai <span className="font-medium">{current?.label}</span></span>
          <button type="button" onClick={() => setStep(1)} className="link cursor-pointer">Ubah</button>
        </div>

        <AuthField id="name" label="Nama lengkap" value={f.name} onChange={set("name")} error={errors.name} autoComplete="name" placeholder="Nama sesuai data sekolah" />
        <AuthField id="email" label="Email" type="email" value={f.email} onChange={set("email")} error={errors.email} autoComplete="email" placeholder="nama@email.com" />
        <AuthField id="ident" label={extra[role!].label} value={f.ident} onChange={set("ident")} error={errors.ident} hint={extra[role!].hint} placeholder={extra[role!].placeholder} />
        <div>
          <AuthField id="password" label="Kata sandi" type="password" value={f.password} onChange={set("password")} error={errors.password} autoComplete="new-password" placeholder="Buat kata sandi" />
          <ul className="mt-2 space-y-1" aria-label="Syarat kata sandi">
            {rules.map((r) => (
              <li key={r.label} className={`flex items-center gap-2 text-xs ${r.ok ? "text-success-ink" : "text-muted"}`}>
                {r.ok ? <Check size={13} /> : <span className="size-1.5 rounded-full bg-line" aria-hidden />}{r.label}
              </li>
            ))}
          </ul>
        </div>
        <AuthField id="confirm" label="Konfirmasi kata sandi" type="password" value={f.confirm} onChange={set("confirm")} error={errors.confirm} autoComplete="new-password" placeholder="Ulangi kata sandi" />

        <div>
          <label className="flex cursor-pointer items-start gap-2.5 text-sm">
            <input type="checkbox" checked={terms} onChange={(e) => setTerms(e.target.checked)} aria-invalid={!!errors.terms} className="mt-0.5 size-4 cursor-pointer accent-navy" />
            <span>Saya menyetujui syarat penggunaan dan kebijakan privasi Learnly.</span>
          </label>
          {errors.terms && <p role="alert" className="mt-1.5 text-xs text-danger-ink">{errors.terms}</p>}
        </div>

        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading && <Loader2 size={16} className="animate-spin" />}{loading ? "Membuat akun…" : "Buat akun"}
        </button>
      </form>
    </AuthShell>
  );
}
