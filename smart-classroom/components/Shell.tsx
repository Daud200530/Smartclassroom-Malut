"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  BookOpen,
  CalendarCheck,
  ClipboardCheck,
  FileText,
  GraduationCap,
  Home,
  Lightbulb,
  Menu,
  MessageSquare,
  ScanFace,
  Sparkles,
  TrendingUp,
  User,
  Users,
  X,
} from "lucide-react";

import {
  LEARNLY_DEMO_STUDENTS,
  getDemoStudentById,
  type DemoStudent,
} from "@/lib/learnly-demo";

export type Role = "guru" | "siswa" | "orang-tua";

const config = {
  guru: {
    base: "/guru",
    user: { name: "Pak Rudy", label: "Guru", initials: "RD" },
    nav: [
      { href: "/guru", label: "Beranda", icon: Home },
      { href: "/guru/kelas", label: "Kelas", icon: Users },
      { href: "/guru/materi", label: "Materi", icon: FileText },
      { href: "/guru/absensi", label: "Absensi", icon: ScanFace },
      { href: "/guru/monitoring", label: "Monitoring", icon: TrendingUp },
    ],
  },

  siswa: {
    base: "/siswa",
    nav: [
      { href: "/siswa", label: "Beranda", icon: Home },
      { href: "/siswa/kelas", label: "Kelas Saya", icon: GraduationCap },
      { href: "/siswa/belajar", label: "Pusat Belajar", icon: BookOpen },
      { href: "/siswa/progres", label: "Progres Saya", icon: TrendingUp },
      { href: "/siswa/rekomendasi", label: "Rekomendasi", icon: Sparkles },
      { href: "/siswa/umpan-balik", label: "Umpan Balik", icon: MessageSquare },
      { href: "/siswa/profil", label: "Profil", icon: User },
    ],
  },

  "orang-tua": {
    base: "/orang-tua",
    user: { name: "Ibu Dewi Stone", label: "Orang tua", initials: "DS" },
    nav: [
      { href: "/orang-tua", label: "Beranda", icon: Home },
      { href: "/orang-tua/perkembangan", label: "Perkembangan Anak", icon: TrendingUp },
      { href: "/orang-tua/kuis", label: "Hasil Kuis", icon: ClipboardCheck },
      { href: "/orang-tua/absensi", label: "Absensi", icon: CalendarCheck },
      { href: "/orang-tua/wawasan", label: "Wawasan Belajar", icon: Lightbulb },
      { href: "/orang-tua/rekomendasi", label: "Rekomendasi", icon: Sparkles },
      { href: "/orang-tua/profil", label: "Profil", icon: User },
    ],
  },
} as const;

export default function Shell({
  role,
  children,
}: {
  role: Role;
  children: React.ReactNode;
}) {
  const { base, nav } = config[role];
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  const [student, setStudent] = useState<DemoStudent>(
    LEARNLY_DEMO_STUDENTS[0]
  );

  useEffect(() => {
    if (role !== "siswa") return;

    const studentId = sessionStorage.getItem("learnly_student_id");

    if (studentId) {
      const currentStudent = getDemoStudentById(studentId);

      if (currentStudent) {
        setStudent(currentStudent);
      }
    }
  }, [role]);

  const user =
    role === "siswa"
      ? {
          name: student.name,
          label: `NIM ${student.nim} · Kelas ${student.grade} SD`,
          initials: student.name
            .split(" ")
            .slice(0, 2)
            .map((part) => part[0])
            .join("")
            .toUpperCase(),
        }
      : config[role].user;

  const active = (href: string) =>
    href === base ? pathname === href : pathname.startsWith(href);

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 flex h-14 items-center justify-between bg-navy px-4 text-white lg:hidden">
        <span className="text-xl font-semibold">Learnly</span>
        <button
          type="button"
          onClick={() => setOpen(true)}
          className="flex size-10 cursor-pointer items-center justify-center rounded-lg hover:bg-white/10"
          aria-label="Buka menu"
        >
          <Menu size={22} />
        </button>
      </header>

      {open && (
        <div
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
          onClick={() => setOpen(false)}
          aria-hidden
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col bg-navy text-white transition-transform lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between px-6 lg:h-20">
          <Link href="/" className="text-2xl font-semibold tracking-tight">
            Learnly
          </Link>
          <button
            type="button"
            onClick={() => setOpen(false)}
            className="flex size-9 cursor-pointer items-center justify-center rounded-lg hover:bg-white/10 lg:hidden"
            aria-label="Tutup menu"
          >
            <X size={20} />
          </button>
        </div>

        <nav
          className="flex-1 space-y-1 overflow-y-auto px-3 py-2"
          aria-label="Navigasi utama"
        >
          {nav.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              onClick={() => setOpen(false)}
              aria-current={active(href) ? "page" : undefined}
              className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-[15px] transition-colors ${
                active(href)
                  ? "bg-white/12 font-medium text-white"
                  : "text-white/70 hover:bg-white/8 hover:text-white"
              }`}
            >
              <Icon size={20} strokeWidth={1.75} />
              {label}
            </Link>
          ))}
        </nav>

        <div className="m-3 flex items-center gap-3 rounded-lg bg-white/8 p-3">
          <span className="flex size-9 items-center justify-center rounded-full bg-white/15 text-sm font-medium">
            {user.initials}
          </span>
          <div className="min-w-0 leading-tight">
            <p className="truncate text-sm font-medium">{user.name}</p>
            <p className="truncate text-xs text-white/60">{user.label}</p>
          </div>
        </div>
      </aside>

      <main className="lg:pl-64">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-8 sm:py-8">
          {children}
        </div>
      </main>
    </div>
  );
}
