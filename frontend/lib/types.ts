// Types partagés entre serveur et navigateur (miroir de backend/app/schemas.py).

export type CourseIcon = "container" | "terminal" | "cluster" | "infra" | "shield" | "flow";

export type CourseSummary = {
  id: string;
  title: string;
  description: string;
  level: "débutant" | "intermédiaire" | "avancé";
  status: "available" | "soon";
  icon: CourseIcon;
  fil_rouge: string;
  module_count: number;
  chapter_count: number;
  total_chapters: number;
  duration_minutes: number;
};

export type ChapterSummary = {
  id: string;
  number: number;
  title: string;
  duration_minutes: number;
  max_score: number;
  step_count: number;
  quiz_points: number;
};

export type ChapterLink = { id: string; number: number; title: string };

export type SoonEntry = { title: string };

export type Module = {
  number: number;
  title: string;
  description: string;
  entries: (ChapterSummary | SoonEntry)[];
};

export type CourseDetail = CourseSummary & { workdir: string; modules: Module[] };

export const isChapter = (entry: ChapterSummary | SoonEntry): entry is ChapterSummary =>
  "id" in entry;

export type Step = {
  id: string;
  title: string;
  points: number;
  body: string;
  hints: string[];
  checks: string[];
};

export type Chapter = {
  id: string;
  course_id: string;
  course_title: string;
  module: { number: number; title: string };
  number: number;
  title: string;
  duration_minutes: number;
  objectives: string[];
  theory: string;
  steps: Step[];
  quiz: { question_count: number; points: number } | null;
  practice_points: number;
  quiz_points: number;
  previous: ChapterLink | null;
  next: ChapterLink | null;
};

export type QuizQuestion = {
  id: string;
  type: "single" | "multiple";
  question: string;
  choices: string[];
  points: number;
};

export type QuizStart = { attempt_id: string; questions: QuizQuestion[]; max_score: number };

export type ForfeitReason = "visibility" | "blur" | "fullscreen" | "navigation";

export type QuizResult = {
  status: "submitted" | "forfeited";
  forfeit_reason: ForfeitReason | null;
  score: number;
  max_score: number;
  results: {
    id: string;
    correct: boolean;
    points_earned: number;
    expected: number[];
    explanation: string;
  }[];
};

export type User = { id: number; login: string; name: string | null; avatar_url: string | null };

export type Me = { user: User; quiz_attempts_per_day: number; is_admin?: boolean };

export type AuthResult = { token: string; user: User };

export type ChapterProgressOut = {
  course_id: string;
  chapter_id: string;
  steps: string[];
  verified: string[];
  best_quiz: number | null;
  attempts_24h: number;
};

export type SearchHit = {
  course_id: string;
  course_title: string;
  chapter_id: string;
  chapter_number: number;
  chapter_title: string;
  kind: "chapitre" | "essentiel" | "etape";
  anchor: string;
  title: string;
  snippet: string;
};

export type Stats = {
  courses_available: number;
  courses_total: number;
  chapters_available: number;
  chapters_total: number;
  steps: number;
  checks: number;
  quiz_questions: number;
  hours: number;
};

export type GlossaryTerm = {
  id: string;
  term: string;
  aliases: string[];
  definition: string;
  see: string | null;
};

// ------------------------------------------------------------- Examen blanc

export type ExamFormatId = "complet" | "entrainement";
export type ExamForfeitReason = ForfeitReason | "timeout";

export type ExamInfo = {
  course_id: string;
  formats: { id: ExamFormatId; title: string; questions: number; minutes: number }[];
  pass_percent: number;
  question_pool: number;
  attempts_per_day: number | null; // null : élève non connecté
  attempts_left: number | null;
  history: {
    attempt_id: string;
    format: ExamFormatId;
    status: "in_progress" | "submitted" | "forfeited";
    score: number | null;
    max_score: number;
    started_at: string;
  }[];
};

export type ExamQuestion = QuizQuestion & { chapter_number: number }; // id = « chapitre/question »

export type ExamStart = {
  attempt_id: string;
  questions: ExamQuestion[];
  max_score: number;
  deadline: string;
  seconds_left: number;
};

export type ExamResult = {
  status: "submitted" | "forfeited";
  forfeit_reason: ExamForfeitReason | null;
  score: number;
  max_score: number;
  percent: number;
  passed: boolean;
  modules: { number: number; title: string; correct: number; total: number }[];
  results: QuizResult["results"];
};

// ------------------------------------------------------------- Révision

export type RevisionItem = {
  course_id: string;
  chapter_id: string;
  chapter_number: number;
  chapter_title: string;
  question: QuizQuestion;
  answered_at: string;
};

export type RevisionFeedback = { correct: boolean; expected: number[]; explanation: string };

/** « plusieurs réponses » à afficher, sauf si l'énoncé le dit déjà. */
export const needsMultipleHint = (q: Pick<QuizQuestion, "type" | "question">) =>
  q.type === "multiple" && !/plusieurs réponses/i.test(q.question);

// ------------------------------------------------------------- Administration

export type ChapterFeedbackSummary = {
  course_id: string;
  chapter_id: string;
  chapter_number: number | null;
  chapter_title: string;
  helpful: number;
  not_helpful: number;
  comments: { helpful: boolean; comment: string; created_at: string }[];
};

// ------------------------------------------------------------- Actualités

export type NewsItem = {
  id: number;
  title: string;
  url: string;
  summary: string;
  source: string;
  source_name: string;
  lang: string;
  tags: string[];
  published_at: string;
};

export type NewsPage = {
  items: NewsItem[];
  total: number;
  page: number;
  pages: number;
  tags: { tag: string; count: number }[];
  sources: { id: string; name: string; lang: string }[];
  last_update: string | null;
};

// ------------------------------------------------------------- Activité et certificats

export type Activity = {
  days: string[]; // dates ISO (heure de Paris) des 12 dernières semaines
  streak: number;
  best_streak: number;
  active_days: number;
  today: string;
};

export type CourseCertificateStatus = {
  course_id: string;
  course_title: string;
  validated: number;
  total: number;
  eligible: boolean;
  certificate_id: string | null;
  issued_at: string | null;
};

export type Certificate = {
  id: string;
  course_id: string;
  course_title: string;
  holder_name: string;
  holder_login: string;
  chapters: number;
  hours: number;
  quiz_percent: number;
  issued_at: string;
};
