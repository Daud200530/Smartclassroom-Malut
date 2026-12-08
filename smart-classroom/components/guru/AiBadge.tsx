import { Badge } from "@/components/ui";
import type { AiStatus } from "@/lib/data";

/** Status pemrosesan AI. Hanya file PDF yang bisa diproses. */
export default function AiBadge({ status }: { status: AiStatus }) {
  if (status === "siap") return <Badge tone="success">AI siap</Badge>;
  if (status === "proses") return <Badge tone="warning">Memproses…</Badge>;
  return <span className="badge bg-canvas text-muted" title="Hanya file PDF yang diproses AI">Tanpa AI</span>;
}
