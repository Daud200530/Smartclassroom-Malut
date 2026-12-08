"use client";

import { useState } from "react";
import FilterChips from "@/components/Chips";
import QuizTable from "@/components/QuizTable";
import { PageHeader } from "@/components/ui";
import { className } from "@/lib/data";
import { me, myClassIds, quizzes } from "@/lib/student-data";

export default function HasilKuis() {
  const [cls, setCls] = useState("all");
  const rows = quizzes.filter((q) => cls === "all" || q.classId === cls);
  return (
    <>
      <PageHeader title="Hasil kuis" description={`Riwayat pengerjaan kuis ${me.first}, nilai yang diperoleh, dan tingkat pemahaman per topik.`} />
      <div className="mb-4">
        <FilterChips label="Filter mata pelajaran" value={cls} onChange={setCls} options={[{ key: "all", label: "Semua" }, ...myClassIds.map((id) => ({ key: id, label: className(id) }))]} />
      </div>
      <section className="card overflow-hidden"><QuizTable rows={rows} /></section>
    </>
  );
}
