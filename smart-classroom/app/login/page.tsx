"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { AlertCircle, Loader2 } from "lucide-react";
import AuthShell from "@/components/auth/AuthShell";
import AuthField, { isEmail } from "@/components/auth/AuthField";
import { getDemoStudentByNim } from "@/lib/learnly-demo";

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

    const identifier = email.trim();
    const next: typeof errors = {};

    if (!identifier) {
      next.email = "Email atau NIM wajib diisi";
    }

    if (!password) {
      next.password = "Kata sandi wajib diisi";
    }

    setErrors(next);
    setFormError("");

    if (Object.keys(next).length) return;

    setLoading(true);

    try {
      const student = getDemoStudentByNim(identifier);

      if (student) {
        sessionStorage.setItem("learnly_student_id", student.studentId);
        router.push("/siswa");
        return;
      }

      if (!isEmail(identifier)) {
        setErrors({
          email: "Masukkan NIM siswa atau email yang valid",
        });
        setLoading(false);
        return;
      }

      sessionStorage.removeItem("learnly_student_id");

      const normalizedEmail = identifier.toLowerCase();

      const role = normalizedEmail.includes("guru")
        ? "guru"
        : normalizedEmail.includes("ortu") ||
            normalizedEmail.includes("orangtua")
          ? "orang-tua"
          : "siswa";

      router.push(`/${role}`);
    } catch {
      setFormError("Terjadi kesalahan. Silakan coba lagi.");
      setLoading(false);
    }
  }

  return (
    <AuthShell
      active="login"
      title="Selamat datang kembali"
      subtitle="Masuk untuk melanjutkan belajar dan memantau perkembangan."
    >
      <form onSubmit={submit} noValidate className="space-y-5">
        {formError && (
          <div
            role="alert"
            className="flex items-start gap-2.5 rounded-lg bg-danger-soft px-3.5 py-3 text-sm text-danger-ink"
          >
            <AlertCircle size={18} className="mt-0.5 shrink-0" />
            {formError}
          </div>
        )}

        <AuthField
          id="email"
          label="Email atau NIM"
          type="text"
          value={email}
          onChange={setEmail}
          error={errors.email}
          autoComplete="username"
          placeholder="Masukkan email atau NIM"
        />

        <AuthField
          id="password"
          label="Kata sandi"
          type="password"
          value={password}
          onChange={setPassword}
          error={errors.password}
          autoComplete="current-password"
          placeholder="Masukkan kata sandi"
        />

        <label className="flex cursor-pointer items-center gap-2.5 text-sm">
          <input
            type="checkbox"
            checked={remember}
            onChange={(e) => setRemember(e.target.checked)}
            className="size-4 cursor-pointer accent-navy"
          />
          Ingat saya di perangkat ini
        </label>

        <button
          type="submit"
          disabled={loading}
          className="btn-primary w-full"
        >
          {loading && <Loader2 size={16} className="animate-spin" />}
          {loading ? "Memproses…" : "Masuk"}
        </button>

        <p className="text-center text-sm text-muted">
          Belum punya akun? <Link href="/register" className="link">Daftar</Link>
        </p>
      </form>
    </AuthShell>
  );
}
