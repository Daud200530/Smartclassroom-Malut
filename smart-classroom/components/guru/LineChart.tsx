/** Grafik garis SVG ringan (tanpa library). Sumbu Y & label lengkap, titik terakhir tersambung. */
export default function LineChart({ data, labels, title }: { data: number[]; labels: string[]; title: string }) {
  const W = 600, H = 240, L = 40, R = 16, T = 16, B = 32;
  const lo = 40, hi = 100, ticks = [40, 55, 70, 85, 100];
  const x = (i: number) => L + (i * (W - L - R)) / Math.max(data.length - 1, 1);
  const y = (v: number) => T + (1 - (Math.max(v, lo) - lo) / (hi - lo)) * (H - T - B);
  const line = data.map((v, i) => `${i ? "L" : "M"}${x(i)},${y(v)}`).join(" ");
  const area = `${line} L${x(data.length - 1)},${H - B} L${x(0)},${H - B} Z`;

  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={title} className="h-auto w-full">
      {ticks.map((t) => (
        <g key={t}>
          <line x1={L} x2={W - R} y1={y(t)} y2={y(t)} stroke="var(--color-line)" />
          <text x={L - 8} y={y(t) + 4} textAnchor="end" fontSize="11" fill="var(--color-muted)">{t}</text>
        </g>
      ))}
      <path d={area} fill="var(--color-accent)" opacity="0.08" />
      <path d={line} fill="none" stroke="var(--color-accent)" strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" />
      {data.map((v, i) => (
        <g key={i}>
          <circle cx={x(i)} cy={y(v)} r="5" fill={i === data.length - 1 ? "var(--color-accent)" : "#fff"} stroke="var(--color-accent)" strokeWidth="2.5">
            <title>{`${labels[i]}: ${v}`}</title>
          </circle>
          <text x={x(i)} y={H - 10} textAnchor="middle" fontSize="11" fill="var(--color-muted)">{labels[i]}</text>
        </g>
      ))}
    </svg>
  );
}
