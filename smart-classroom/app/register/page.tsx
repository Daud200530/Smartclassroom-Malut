import RegisterForm, { type Role } from "./RegisterForm";

export default async function RegisterPage({ searchParams }: { searchParams: Promise<{ peran?: string }> }) {
  const { peran } = await searchParams;
  const valid: Role[] = ["siswa", "guru", "orang-tua"];
  return <RegisterForm initialRole={valid.includes(peran as Role) ? (peran as Role) : null} />;
}
