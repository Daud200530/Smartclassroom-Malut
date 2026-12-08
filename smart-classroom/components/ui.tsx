
import type { ReactNode } from "react";

export type Risk = "high" | "medium" | "low";

export type Topic = {
  name: string;
  score: number;
};

export function PageHeader({
  title,
  description,
  action,
}: {
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {description && (
          <p className="mt-1 max-w-xl text-sm text-muted">{description}</p>
        )}
      </div>
      {action}
    </div>
  );
}

export function Card({
  title,
  action,
  children,
  className = "",
}: {
  title?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`card p-5 ${className}`}>
      {(title || action) && (
        <div className="mb-4 flex items-center justify-between gap-3">
          <h2 className="text-base font-semibold">{title}</h2>
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

export function StatCard({
  label,
  value,
  hint,
  icon,
}: {
  label: string;
  value: string | number;
  hint?: string;
  icon: ReactNode;
}) {
  return (
    <div className="card flex items-start justify-between gap-3 p-5">
      <div>
        <p className="text-sm text-muted">{label}</p>
        <p className="mt-2 text-3xl font-semibold tabular-nums">{value}</p>
        {hint && <p className="mt-1 text-xs text-muted">{hint}</p>}
      </div>
      <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-canvas text-muted">
        {icon}
      </span>
    </div>
  );
}

export type Tone = "success" | "warning" | "danger";

export const toneOf = (score: number): Tone =>
  score >= 80 ? "success" : score >= 60 ? "warning" : "danger";

const bar: Record<Tone, string> = {
  success: "bg-success",
  warning: "bg-warning",
  danger: "bg-danger",
};

const soft: Record<Tone, string> = {
  success: "bg-success-soft text-success-ink",
  warning: "bg-warning-soft text-warning-ink",
  danger: "bg-danger-soft text-danger-ink",
};

export function Badge({
  tone,
  children,
}: {
  tone: Tone;
  children: ReactNode;
}) {
  return (
    <span className={`badge ${soft[tone]}`}>
      <span className={`size-1.5 rounded-full ${bar[tone]}`} aria-hidden />
      {children}
    </span>
  );
}

export const MasteryBadge = ({ score }: { score: number }) => {
  const t = toneOf(score);

  return (
    <Badge tone={t}>
      {t === "success"
        ? "Dikuasai"
        : t === "warning"
          ? "Perlu ditinjau"
          : "Kesenjangan kritis"}
    </Badge>
  );
};

const riskMap: Record<Risk, { tone: Tone; label: string }> = {
  high: { tone: "danger", label: "Risiko tinggi" },
  medium: { tone: "warning", label: "Risiko sedang" },
  low: { tone: "success", label: "Risiko rendah" },
};

export const RiskBadge = ({ risk }: { risk: Risk }) => (
  <Badge tone={riskMap[risk].tone}>{riskMap[risk].label}</Badge>
);

export function ProgressBar({
  value,
  tone,
  label,
}: {
  value: number;
  tone?: Tone;
  label: string;
}) {
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuenow={value}
      aria-valuemin={0}
      aria-valuemax={100}
      className="h-2 w-full overflow-hidden rounded-full bg-line"
    >
      <div
        className={`h-full rounded-full ${tone ? bar[tone] : "bg-navy"}`}
        style={{ width: `${value}%` }}
      />
    </div>
  );
}

export function TopicList({ topics }: { topics: Topic[] }) {
  return (
    <ul className="space-y-4">
      {topics.map((t) => (
        <li key={t.name}>
          <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2">
            <span className="text-sm font-medium">{t.name}</span>
            <span className="flex items-center gap-2">
              <MasteryBadge score={t.score} />
              <span className="w-10 text-right text-sm font-semibold tabular-nums">
                {t.score}%
              </span>
            </span>
          </div>
          <ProgressBar
            value={t.score}
            tone={toneOf(t.score)}
            label={t.name}
          />
        </li>
      ))}
    </ul>
  );
}

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: ReactNode;
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center px-6 py-14 text-center">
      <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-canvas text-muted">
        {icon}
      </span>
      <p className="font-semibold">{title}</p>
      <p className="mt-1 max-w-sm text-sm text-muted">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export const UnderstandBadge = ({ score }: { score: number }) => {
  const t = toneOf(score);

  return (
    <Badge tone={t}>
      {t === "success"
        ? "Paham"
        : t === "warning"
          ? "Cukup paham"
          : "Perlu latihan"}
    </Badge>
  );
};
