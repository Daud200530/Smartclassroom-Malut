import { lessons } from "@/lib/lessons";
import LearningCenter from "./LearningCenter";

export default async function BelajarPage({ searchParams }: { searchParams: Promise<{ materi?: string }> }) {
  const { materi } = await searchParams;
  const initial = lessons.some((l) => l.id === materi) ? materi! : lessons[0].id;
  return <LearningCenter initialId={initial} />;
}
