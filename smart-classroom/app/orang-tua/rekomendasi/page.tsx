import { PageHeader } from "@/components/ui";
import RecommendationList from "@/components/RecommendationList";
import { me, parentRecs } from "@/lib/student-data";

export default function RekomendasiOrtu() {
  return (
    <>
      <PageHeader title="Rekomendasi" description={`Materi, latihan, dan aktivitas yang bisa dilakukan ${me.first} di rumah, berdasarkan hasil kuisnya.`} />
      <RecommendationList items={parentRecs} doneLabel="Tandai sudah dilakukan" />
    </>
  );
}
