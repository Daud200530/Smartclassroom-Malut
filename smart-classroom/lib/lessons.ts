// Konten belajar hasil olahan AI dari materi guru (contoh statis).
export type Lesson = {
  id: string; title: string; classId: string; topic: string; file: { title: string; meta: string };
  summary: string[]; concepts: { term: string; def: string }[]; flashcards: { q: string; a: string }[];
  quiz: { q: string; options: string[]; answer: number; why: string }[];
};

export const lessons: Lesson[] = [
  {
    id: "punnett", title: "Persilangan Monohibrid & Punnett Square", classId: "bio", topic: "Punnett Square Probability",
    file: { title: "Genetics vocabulary set", meta: "PDF · 6 halaman" },
    summary: [
      "Persilangan monohibrid mempelajari pewarisan satu sifat yang dikendalikan sepasang alel. Alel dominan (huruf besar) menutupi alel resesif (huruf kecil) pada individu heterozigot.",
      "Punnett square memetakan semua kombinasi gamet dari kedua induk, sehingga peluang genotipe dan fenotipe keturunan dapat dihitung. Persilangan Aa × Aa menghasilkan rasio genotipe 1 AA : 2 Aa : 1 aa dan rasio fenotipe 3 dominan : 1 resesif.",
    ],
    concepts: [
      { term: "Alel", def: "Bentuk alternatif dari satu gen." },
      { term: "Genotipe", def: "Susunan alel pada individu, misalnya Aa." },
      { term: "Fenotipe", def: "Sifat yang tampak sebagai hasil genotipe." },
      { term: "Homozigot & heterozigot", def: "Alel kembar (AA/aa) dibanding alel berbeda (Aa)." },
    ],
    flashcards: [
      { q: "Rasio fenotipe persilangan Aa × Aa?", a: "3 dominan : 1 resesif." },
      { q: "Apa itu genotipe heterozigot?", a: "Susunan dua alel yang berbeda, misalnya Aa." },
      { q: "Peluang anak aa dari Aa × Aa?", a: "1/4 atau 25%." },
      { q: "Fungsi Punnett square?", a: "Memetakan kombinasi gamet untuk menghitung peluang keturunan." },
    ],
    quiz: [
      { q: "Peluang keturunan homozigot resesif dari Aa × Aa?", options: ["0%", "25%", "50%", "75%"], answer: 1, why: "Hanya 1 dari 4 kotak Punnett berisi aa." },
      { q: "Semua keturunan F1 dari AA × aa bergenotipe…", options: ["AA", "Aa", "aa", "Campuran AA dan aa"], answer: 1, why: "Setiap anak menerima satu A dan satu a." },
      { q: "Individu bergenotipe Aa disebut…", options: ["Homozigot dominan", "Homozigot resesif", "Heterozigot", "Haploid"], answer: 2, why: "Dua alel berbeda berarti heterozigot." },
    ],
  },
  {
    id: "mitosis", title: "Mitosis: Tahapan Pembelahan Sel", classId: "bio", topic: "Cell Division (Mitosis)",
    file: { title: "Cell division study notes", meta: "PDF · 14 halaman" },
    summary: [
      "Mitosis adalah pembelahan sel yang menghasilkan dua sel anak identik dengan jumlah kromosom sama seperti sel induk. Proses ini penting untuk pertumbuhan dan perbaikan jaringan.",
      "Tahapannya berurutan: profase, metafase, anafase, telofase, lalu sitokinesis yang memisahkan sitoplasma.",
    ],
    concepts: [
      { term: "Kromatid", def: "Salinan identik kromosom hasil replikasi DNA." },
      { term: "Gelendong", def: "Serat protein yang menarik kromosom." },
      { term: "Metafase", def: "Kromosom berjajar di bidang ekuator sel." },
      { term: "Sitokinesis", def: "Pembelahan sitoplasma menjadi dua sel." },
    ],
    flashcards: [
      { q: "Urutan tahap mitosis?", a: "Profase → Metafase → Anafase → Telofase." },
      { q: "Pada tahap apa kromatid terpisah?", a: "Anafase." },
      { q: "Berapa sel anak hasil mitosis?", a: "Dua sel yang identik." },
      { q: "Kapan kromosom berjajar di tengah sel?", a: "Metafase." },
    ],
    quiz: [
      { q: "Kromosom berjajar di bidang ekuator pada tahap…", options: ["Profase", "Metafase", "Anafase", "Telofase"], answer: 1, why: "Itu ciri khas metafase." },
      { q: "Hasil mitosis satu sel diploid?", options: ["2 sel diploid identik", "4 sel haploid", "2 sel haploid", "4 sel diploid berbeda"], answer: 0, why: "Mitosis menghasilkan dua sel anak identik." },
      { q: "Fungsi utama mitosis?", options: ["Pembentukan gamet", "Pertumbuhan dan perbaikan jaringan", "Variasi genetik", "Sintesis protein"], answer: 1, why: "Gamet dibentuk lewat meiosis, bukan mitosis." },
    ],
  },
  {
    id: "stoikiometri", title: "Stoikiometri Dasar", classId: "chem", topic: "Stoichiometry",
    file: { title: "Periodic table quick reference", meta: "PDF · 1 halaman" },
    summary: [
      "Stoikiometri mempelajari hubungan kuantitatif antar zat dalam reaksi kimia berdasarkan persamaan reaksi yang sudah setara.",
      "Koefisien reaksi menyatakan perbandingan mol. Langkah umum: ubah massa ke mol, gunakan perbandingan koefisien, lalu ubah mol ke massa zat yang dicari.",
    ],
    concepts: [
      { term: "Mol", def: "Satuan jumlah zat, setara 6,02 × 10²³ partikel." },
      { term: "Massa molar", def: "Massa satu mol zat dalam g/mol." },
      { term: "Reaktan pembatas", def: "Reaktan yang habis lebih dulu dan membatasi produk." },
      { term: "Hasil teoretis", def: "Jumlah produk maksimum dari perhitungan." },
    ],
    flashcards: [
      { q: "Rumus mol dari massa?", a: "mol = massa ÷ massa molar." },
      { q: "Arti koefisien dalam persamaan reaksi?", a: "Perbandingan mol antar zat." },
      { q: "Apa itu reaktan pembatas?", a: "Reaktan yang habis lebih dulu dan menentukan jumlah produk." },
      { q: "Bilangan Avogadro?", a: "6,02 × 10²³ partikel per mol." },
    ],
    quiz: [
      { q: "Berapa mol dalam 36 g H₂O (Mr = 18)?", options: ["1 mol", "2 mol", "18 mol", "36 mol"], answer: 1, why: "36 ÷ 18 = 2 mol." },
      { q: "Pada 2H₂ + O₂ → 2H₂O, perbandingan mol H₂ : H₂O?", options: ["1 : 2", "2 : 1", "1 : 1", "2 : 3"], answer: 2, why: "Koefisien H₂ dan H₂O sama-sama 2." },
      { q: "Reaktan pembatas adalah reaktan yang…", options: ["Paling banyak", "Habis lebih dulu", "Paling berat", "Berperan sebagai katalis"], answer: 1, why: "Ia membatasi jumlah produk yang terbentuk." },
    ],
  },
];
export const lessonForTopic = (topic: string) => lessons.find((l) => l.topic === topic);
