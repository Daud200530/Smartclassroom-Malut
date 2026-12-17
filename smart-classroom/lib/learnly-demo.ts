export type DemoStudent = {
  studentId: string;
  name: string;
  nim: string;
  grade: number;
  quizId: string;
};

export const LEARNLY_DEMO_STUDENTS: DemoStudent[] = [
  {
    studentId: "S0001",
    name: "Fernando Junior",
    nim: "064002300026",
    grade: 1,
    quizId: "QUIZ-PKN-KELAS-1-01",
  },
  {
    studentId: "S0002",
    name: "Daud Jitmau",
    nim: "064002300024",
    grade: 1,
    quizId: "QUIZ-PKN-KELAS-1-01",
  },
  {
    studentId: "S0003",
    name: "Akbar Mus",
    nim: "064002300034",
    grade: 2,
    quizId: "QUIZ-PKN-KELAS-2-01",
  },
  {
    studentId: "S0004",
    name: "Dewanto",
    nim: "065002300002",
    grade: 2,
    quizId: "QUIZ-PKN-KELAS-2-01",
  },
  {
    studentId: "S0005",
    name: "Iqbal Maulana",
    nim: "064002300023",
    grade: 3,
    quizId: "QUIZ-PKN-KELAS-3-01",
  },
  {
    studentId: "S0006",
    name: "Rafael",
    nim: "06400230036",
    grade: 3,
    quizId: "QUIZ-PKN-KELAS-3-01",
  },
  {
    studentId: "S0007",
    name: "Ahmad Fairuz",
    nim: "064102600022",
    grade: 4,
    quizId: "QUIZ-PKN-KELAS-4-01",
  },
  {
    studentId: "S0008",
    name: "Dimas Syahputra",
    nim: "064002200041",
    grade: 5,
    quizId: "QUIZ-PKN-KELAS-5-01",
  },
  {
    studentId: "S0009",
    name: "Andi Pratama (Fiktif)",
    nim: "DEMO0009",
    grade: 6,
    quizId: "QUIZ-PKN-KELAS-6-01",
  },
  {
    studentId: "S0010",
    name: "Siti Amelia (Fiktif)",
    nim: "DEMO0010",
    grade: 6,
    quizId: "QUIZ-PKN-KELAS-6-01",
  },
];

export function getDemoStudentByNim(nim: string) {
  return LEARNLY_DEMO_STUDENTS.find(
    (student) => student.nim.toLowerCase() === nim.trim().toLowerCase()
  );
}

export function getDemoStudentById(studentId: string) {
  return LEARNLY_DEMO_STUDENTS.find(
    (student) => student.studentId === studentId
  );
}

// Alias untuk menjaga kompatibilitas komponen demo lama.
export const LEARNLY_DEMO_STUDENT = LEARNLY_DEMO_STUDENTS[0];
