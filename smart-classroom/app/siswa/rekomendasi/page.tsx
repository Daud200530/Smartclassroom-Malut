import { PageHeader } from "@/components/ui";
import RecommendationList from "@/components/RecommendationList";
import { studentRecs } from "@/lib/student-data";

export default function Rekomendasi() {
  return (
    <>
      <PageHeader title="Rekomendasi" description="Materi dan latihan tambahan yang disarankan AI berdasarkan hasil kuis dan umpan balikmu." />
      <RecommendationList items={studentRecs} doneLabel="Tandai selesai" />
    </>
  );
}
