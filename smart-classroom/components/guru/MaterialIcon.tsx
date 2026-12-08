
import {
  BookOpen,
  ClipboardList,
  FileText,
  ListChecks,
  Play,
  Presentation,
} from "lucide-react";

import type { LucideIcon } from "lucide-react";

type MaterialType =
  | "Lembar kerja"
  | "Presentasi"
  | "Bacaan"
  | "Video"
  | "Panduan belajar"
  | "Rubrik";

const icons: Record<MaterialType, LucideIcon> = {
  "Lembar kerja": FileText,
  Presentasi: Presentation,
  Bacaan: BookOpen,
  Video: Play,
  "Panduan belajar": ListChecks,
  Rubrik: ClipboardList,
};

/** Semua ikon materi memakai satu gaya netral agar tidak ramai & tidak menyerupai tombol. */
export default function MaterialIcon({
  type,
}: {
  type: MaterialType;
}) {
  const Icon = icons[type];

  return (
    <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-canvas text-muted">
      <Icon size={18} strokeWidth={1.75} />
    </span>
  );
}
