import Link from "next/link";

export default function Home() {
  return (
    <div className="flex min-h-screen flex-col bg-canvas">
      <main className="flex flex-1 flex-col items-center justify-center px-4 text-center">
        <h1 className="text-5xl font-semibold tracking-tight text-navy sm:text-6xl">Learnly</h1>
        <p className="mt-3 text-muted">Smart Classroom Learning Management &amp; Analytics Platform</p>
        <div className="mt-10 flex flex-wrap justify-center gap-3">
          <Link href="/login" className="btn-primary px-8">Masuk</Link>
          <Link href="/register" className="btn-secondary px-8">Daftar</Link>
        </div>
      </main>

      {/* Pratinjau tampilan selama pengembangan; hapus setelah autentikasi aktif */}
      <footer className="px-4 py-6">
        <nav aria-label="Pratinjau tampilan" className="flex items-center justify-center gap-4 text-xs text-muted">
          <span>Pratinjau:</span>
          <Link href="/guru" className="hover:text-ink">Guru</Link>
          <Link href="/siswa" className="hover:text-ink">Siswa</Link>
          <Link href="/orang-tua" className="hover:text-ink">Orang tua</Link>
        </nav>
      </footer>
    </div>
  );
}
