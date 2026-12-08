"use client";

export default function FilterChips<T extends string>({ options, value, onChange, label }: { options: { key: T; label: string }[]; value: T; onChange: (v: T) => void; label: string }) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o.key} type="button" onClick={() => onChange(o.key)} aria-pressed={value === o.key}
          className={`cursor-pointer rounded-full border px-3 py-1 text-xs font-medium transition-colors ${value === o.key ? "border-navy bg-navy text-white" : "border-line bg-white text-ink hover:bg-canvas"}`}>
          {o.label}
        </button>
      ))}
    </div>
  );
}
