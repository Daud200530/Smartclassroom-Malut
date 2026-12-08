"use client";

import { useState, type ReactNode } from "react";
import { Eye, EyeOff } from "lucide-react";

type Props = {
  id: string; label: string; value: string; onChange: (v: string) => void;
  type?: string; error?: string; hint?: string; autoComplete?: string; placeholder?: string; labelAction?: ReactNode;
};

export default function AuthField({ id, label, value, onChange, type = "text", error, hint, autoComplete, placeholder, labelAction }: Props) {
  const [show, setShow] = useState(false);
  const isPw = type === "password";
  const note = error ? `${id}-error` : hint ? `${id}-hint` : undefined;

  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between gap-3">
        <label htmlFor={id} className="text-sm font-medium">{label}</label>
        {labelAction}
      </div>
      <div className="relative">
        <input id={id} name={id} type={isPw && show ? "text" : type} value={value} onChange={(e) => onChange(e.target.value)}
          autoComplete={autoComplete} placeholder={placeholder} aria-invalid={!!error} aria-describedby={note}
          className={`input ${isPw ? "pr-11" : ""} ${error ? "border-danger" : ""}`} />
        {isPw && (
          <button type="button" onClick={() => setShow(!show)} aria-label={show ? "Sembunyikan kata sandi" : "Tampilkan kata sandi"} className="btn-icon absolute right-1 top-1/2 size-8 -translate-y-1/2">
            {show ? <EyeOff size={17} strokeWidth={1.75} /> : <Eye size={17} strokeWidth={1.75} />}
          </button>
        )}
      </div>
      {error ? <p id={note} role="alert" className="mt-1.5 text-xs text-danger-ink">{error}</p> : hint && <p id={note} className="mt-1.5 text-xs text-muted">{hint}</p>}
    </div>
  );
}

export const isEmail = (v: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
export const pwRules = (v: string) => [
  { ok: v.length >= 8, label: "Minimal 8 karakter" },
  { ok: /[A-Za-z]/.test(v) && /\d/.test(v), label: "Mengandung huruf dan angka" },
];
