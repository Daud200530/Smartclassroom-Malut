import Link from "next/link";

export default function AuthShell({ title, subtitle, active, children }: { title: string; subtitle?: string; active?: "login" | "register"; children: React.ReactNode }) {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-canvas px-4 py-10">
      <Link href="/" className="mb-8 text-3xl font-semibold tracking-tight text-navy">Learnly</Link>
      <div className="card w-full max-w-md p-6 sm:p-8">
        {active && (
          <nav aria-label="Masuk atau daftar" className="mb-8 grid grid-cols-2 rounded-lg bg-canvas p-1 text-sm font-medium">
            {([["login", "/login", "Masuk"], ["register", "/register", "Daftar"]] as const).map(([k, href, label]) => (
              <Link key={k} href={href} aria-current={active === k ? "page" : undefined}
                className={`rounded-md py-2 text-center transition-colors ${active === k ? "bg-white text-ink shadow-sm" : "text-muted hover:text-ink"}`}>{label}</Link>
            ))}
          </nav>
        )}
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-muted">{subtitle}</p>}
        <div className="mt-8">{children}</div>
      </div>
    </main>
  );
}
