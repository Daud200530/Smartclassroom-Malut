"use client";

import { useState } from "react";
import { Check } from "lucide-react";
import { Card } from "@/components/ui";
import { Field } from "@/components/Modal";

type F = { name: string; label: string; value: string; readOnly?: boolean; type?: string };
type N = { key: string; label: string; desc: string; on: boolean };

export default function ProfileForm({ fields, notifications }: { fields: F[]; notifications: N[] }) {
  const [saved, setSaved] = useState(false);
  const [notif, setNotif] = useState<Record<string, boolean>>(Object.fromEntries(notifications.map((n) => [n.key, n.on])));

  function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    // TODO: PATCH /api/profil (fields + notif)
    setSaved(true);
  }

  return (
    <form onSubmit={submit} onChange={() => setSaved(false)} className="grid gap-6 lg:grid-cols-2">
      <Card title="Informasi akun">
        <div className="space-y-4">
          {fields.map((f) => (
            <Field key={f.name} label={f.label} hint={f.readOnly ? "Diatur oleh sekolah" : undefined}>
              <input name={f.name} type={f.type ?? "text"} defaultValue={f.value} readOnly={f.readOnly} className={`input ${f.readOnly ? "bg-canvas text-muted" : ""}`} />
            </Field>
          ))}
        </div>
      </Card>

      <Card title="Notifikasi">
        <ul className="divide-y divide-line">
          {notifications.map((n) => (
            <li key={n.key} className="flex items-center justify-between gap-4 py-3 first:pt-0 last:pb-0">
              <div><p className="text-sm font-medium">{n.label}</p><p className="text-xs text-muted">{n.desc}</p></div>
              <button type="button" role="switch" aria-checked={notif[n.key]} aria-label={n.label} onClick={() => { setNotif((s) => ({ ...s, [n.key]: !s[n.key] })); setSaved(false); }}
                className={`relative h-6 w-11 shrink-0 cursor-pointer rounded-full transition-colors ${notif[n.key] ? "bg-navy" : "bg-line"}`}>
                <span className={`absolute left-0.5 top-0.5 size-5 rounded-full bg-white shadow transition-transform ${notif[n.key] ? "translate-x-5" : ""}`} />
              </button>
            </li>
          ))}
        </ul>
      </Card>

      <div className="flex items-center gap-4 lg:col-span-2">
        <button type="submit" className="btn-primary">Simpan perubahan</button>
        {saved && <span className="flex items-center gap-1.5 text-sm text-success-ink" role="status"><Check size={16} />Perubahan tersimpan</span>}
      </div>
    </form>
  );
}
