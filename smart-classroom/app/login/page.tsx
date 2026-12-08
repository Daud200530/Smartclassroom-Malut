"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { AlertCircle, Loader2 } from "lucide-react";
import AuthShell from "@/components/auth/AuthShell";
import AuthField, { isEmail } from "@/components/auth/AuthField";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(true);
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});
  const [formError, setFormError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const next: typeof errors = {};
    if (!email) next.email = "Email wajib diisi";
    else if (!isEmail(email)) next.email = "Format email tidak valid";
    if (!password) next.password = "Kata sandi wajib diisi";
    setErrors(next);
    setFormError("");
    if (Object.keys(next).length) return;

    setLoading(true);
    try {
      // TODO: ganti dengan panggilan API, mis.
      // const res = await fetch("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password, remember }) });
      // if (!res.ok) throw new Error(); const { role } = await res.json();
      const role = email.includes("guru") ? "guru" : email.includes("ortu") || email.includes("orangtua") ? "orang-tua" : "siswa"; // placeholder demo
      router.push(`/${role}`);
    } catch {
      setFormError("Email atau kata sandi salah. Silakan coba lagi.");
      setLoading(false);
    }
  }

  return (
    <AuthShell active="login" title="Selamat datang kembali" subtitle="Masuk untuk melanjutkan belajar dan memantau perkembangan.">
      <form onSubmit={submit} noValidate className="space-y-5">
        {formError && <div role="alert" className="flex items-start gap-2.5 rounded-lg bg-danger-soft px-3.5 py-3 text-sm text-danger-ink"><AlertCircle size={18} className="mt-0.5 shrink-0" />{formError}</div>}
        <AuthField id="email" label="Email" type="email" value={email} onChange={setEmail} error={errors.email} autoComplete="email" placeholder="nama@email.com" />
        <AuthField id="password" label="Kata sandi" type="password" value={password} onChange={setPassword} error={errors.password} autoComplete="current-password" placeholder="Masukkan kata sandi" />
        <label className="flex cursor-pointer items-center gap-2.5 text-sm">
          <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} className="size-4 cursor-pointer accent-navy" />
          Ingat saya di perangkat ini
        </label>
        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading && <Loader2 size={16} className="animate-spin" />}{loading ? "Memproses…" : "Masuk"}
        </button>
        <p className="text-center text-sm text-muted">Belum punya akun? <Link href="/register" className="link">Daftar</Link></p>
      </form>
    </AuthShell>
  );
}
