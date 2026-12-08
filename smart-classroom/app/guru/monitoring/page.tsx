import { classes } from "@/lib/data";
import MonitoringView from "./MonitoringView";

export default async function MonitoringPage({ searchParams }: { searchParams: Promise<{ kelas?: string }> }) {
  const { kelas } = await searchParams;
  const initial = kelas && classes.some((c) => c.id === kelas) ? kelas : "all";
  return <MonitoringView key={initial} initialClass={initial} />;
}
