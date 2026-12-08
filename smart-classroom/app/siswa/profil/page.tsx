import { PageHeader } from "@/components/ui";
import ProfileForm from "@/components/ProfileForm";
import { me } from "@/lib/student-data";

export default function ProfilSiswa() {
  return (
    <>
      <PageHeader title="Profil" description="Kelola informasi akun dan pengaturan notifikasimu." />
      <ProfileForm
        fields={[
          { name: "name", label: "Nama lengkap", value: me.name },
          { name: "email", label: "Email", value: me.email, type: "email" },
          { name: "nis", label: "NIS", value: me.nis, readOnly: true },
          { name: "grade", label: "Tingkat", value: `Kelas ${me.grade}`, readOnly: true },
          { name: "school", label: "Sekolah", value: me.school, readOnly: true },
        ]}
        notifications={[
          { key: "quiz", label: "Pengingat kuis", desc: "Ingatkan sebelum kuis dimulai", on: true },
          { key: "rec", label: "Rekomendasi baru", desc: "Saat AI menyiapkan latihan tambahan", on: true },
          { key: "material", label: "Materi baru", desc: "Saat guru membagikan materi", on: false },
        ]}
      />
    </>
  );
}
