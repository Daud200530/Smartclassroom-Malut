import { Card, PageHeader } from "@/components/ui";
import ProfileForm from "@/components/ProfileForm";
import { me, parent } from "@/lib/student-data";

export default function ProfilOrtu() {
  return (
    <>
      <PageHeader title="Profil" description="Kelola informasi akun dan lihat profil anak yang terhubung." />
      <ProfileForm
        fields={[
          { name: "name", label: "Nama lengkap", value: parent.name },
          { name: "email", label: "Email", value: parent.email, type: "email" },
          { name: "phone", label: "Nomor telepon", value: parent.phone, type: "tel" },
          { name: "relation", label: "Hubungan dengan siswa", value: parent.relation, readOnly: true },
        ]}
        notifications={[
          { key: "weekly", label: "Laporan mingguan", desc: "Ringkasan perkembangan setiap Minggu", on: true },
          { key: "quiz", label: "Hasil kuis baru", desc: "Saat anak menyelesaikan kuis", on: true },
          { key: "alert", label: "Peringatan topik lemah", desc: "Saat skor topik di bawah 60", on: true },
        ]}
      />
      <Card title="Anak yang terhubung" className="mt-6">
        <div className="flex items-center gap-4">
          <span className="flex size-11 items-center justify-center rounded-full bg-canvas text-sm font-medium text-ink">ES</span>
          <div><p className="font-medium">{me.name}</p><p className="text-sm text-muted">Kelas {me.grade} · NIS {me.nis} · {me.school}</p></div>
        </div>
      </Card>
    </>
  );
}
