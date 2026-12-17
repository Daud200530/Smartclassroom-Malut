import { PageHeader } from "@/components/ui";
import DeepFMRecommendations from "@/components/DeepFMRecommendations";

export default function Rekomendasi() {
  return (
    <>
      <PageHeader
        title="Rekomendasi"
        description="Materi pembelajaran yang direkomendasikan AI berdasarkan profil dan riwayat belajar siswa."
      />
      <DeepFMRecommendations />
    </>
  );
}
