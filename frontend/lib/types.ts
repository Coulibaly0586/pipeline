// Types partagés entre serveur et navigateur (miroir de backend/app/schemas.py).

export type CourseIcon = "container" | "terminal" | "cluster" | "infra" | "shield" | "flow" | "branch" | "gear" | "chart" | "sync" | "lock" | "key" | "network" | "fox" | "pager";

export type CourseKind = "cours" | "mission"; // mission : une mise en situation

export type CourseSummary = {
  id: string;
  kind: CourseKind;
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
  projet: boolean; // projet final : cahier des charges, sans pas à pas
};

export type ChapterLink = { id: string; number: number; title: string };

export type SoonEntry = { title: string };

export type Module = {
  number: number;
  title: string;
  description: string;
  entries: (ChapterSummary | SoonEntry)[];
};

export type MissionBrief = {
  entreprise: string;
  demandeur: string;
  demande: string; // Markdown
  contraintes: string[];
  livrables: string[];
  prerequis: string[]; // identifiants des cours conseillés avant
  duree_heures: number;
};

export type CourseDetail = CourseSummary & {
  mission: MissionBrief | null;
  workdir: string;
  codespaces: boolean; // le cours se suit dans GitHub Codespaces (.devcontainer/lab)
  codespaces_note: string | null;
  modules: Module[];
};

export const isChapter = (entry: ChapterSummary | SoonEntry): entry is ChapterSummary =>
  "id" in entry;

export type Step = {
  id: string;
  title: string;
  points: number;
  body: string;
  hints: string[];
  checks: string[];
  imprevu: boolean; // mise en situation : un événement qui surgit en cours de mission
};

export type Chapter = {
  id: string;
  course_id: string;
  course_kind: CourseKind;
  course_title: string;
  module: { number: number; title: string };
  number: number;
  title: string;
  duration_minutes: number;
  objectives: string[];
  projet: boolean;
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

export type Role = "eleve" | "editeur" | "admin";
export type Me = {
  user: User;
  quiz_attempts_per_day: number;
  is_admin?: boolean;
  role?: Role;
  public_profile?: boolean; // profil public (/u/<login>) activé
};

/** Le portfolio public d'un élève qui l'a activé : seulement ce qu'il a réussi. */
export type PublicProfile = {
  login: string;
  name: string | null;
  avatar_url: string | null;
  member_since: string;
  validated_chapters: number;
  certificates: { id: string; course_id: string; course_title: string; issued_at: string }[];
  projects: { course_id: string; course_title: string; icon: CourseIcon; chapter_id: string; title: string }[];
  badges: { course_id: string; course_title: string; icon: CourseIcon; module_title: string }[];
};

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
  kind: "chapitre" | "essentiel" | "etape" | "article"; // article : chapter_id porte le slug du billet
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
  streak: number; // bonnes réponses espacées depuis la dernière erreur
};

export type RevisionFeedback = {
  correct: boolean;
  expected: number[];
  explanation: string;
  streak: number;
  next_review_at: string | null; // null : maîtrisée
  mastered: boolean;
};

export type RevisionSummary = {
  due: number;
  scheduled: number;
  mastered: number;
  next_due_at: string | null;
  intervals_days: number[]; // intervalles de la révision espacée, définis par l'API
};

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
  resume_fr?: string | null; // résumé en français écrit par Claude, s'il existe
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

// ------------------------------------------------------------- Backoffice

export type AdminOverview = {
  users: number;
  active_7d: number;
  editors: number;
  admins: number;
  suspended: number;
  steps_done: number;
  steps_verified: number;
  quiz_attempts: number;
  certificates: number;
  feedback: number;
  news_items: number;
  proposals: number;
  courses: number;
  chapters: number;
};

export type AdminUserRow = {
  id: number;
  login: string;
  name: string | null;
  avatar_url: string | null;
  role: Role;
  role_locked: boolean;
  suspended: boolean;
  dev_account: boolean;
  created_at: string;
  steps: number;
  verified: number;
  quiz_attempts: number;
  certificates: number;
  last_activity: string | null;
};

export type Paged<T> = { items: T[]; total: number; page: number; pages: number };

export type AdminCertificate = {
  id: string;
  course_id: string;
  course_title: string;
  holder_login: string;
  quiz_percent: number;
  issued_at: string;
};

export type AdminNewsSource = {
  id: string;
  name: string;
  url: string;
  lang: string;
  filtered: boolean;
  items: number;
  hidden: number;
  last_run: string | null;
  last_status: string | null;
};

export type AdminNewsItem = { id: number; title: string; url: string; source: string; published_at: string; hidden: boolean };

export type AuditRow = {
  id: number;
  actor_login: string;
  action: string;
  target: string;
  details: Record<string, unknown>;
  at: string;
};

export type ContentStatus = { github_configured: boolean; repo: string; base: string };

export type ContentTree = {
  courses: {
    id: string;
    title: string;
    status: string;
    modules: { index: number; number: number; title: string; chapters: { id: string; number: number; title: string }[] }[];
  }[];
  files: { path: string; size: number }[];
};

export type ContentChanges = Record<string, string | null>;
export type ContentValidation = { ok: boolean; errors: string[]; summary?: string | null };

export type ContentProposal = {
  id: string;
  title: string;
  author_login: string;
  files: string[];
  pr_number: number;
  pr_url: string;
  state: "open" | "merged" | "closed" | "unknown";
  created_at: string;
};

export type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; detail?: unknown };

// ------------------------------------------------------------- Analyse pédagogique

export type CourseAnalytics = {
  course_id: string;
  course_title: string;
  days: number | null;
  learners: number;
  check_attempts: number;
  steps_measured: number;
  chapters: { id: string; number: number; title: string; started: number; completed: number; helpful: number; feedback: number }[];
  blockers: {
    chapter_id: string;
    chapter_number: number;
    step_id: string;
    step_number: number;
    step_title: string;
    path: string;
    attempts: number;
    failures: number;
    learners: number;
    stuck: number;
    success_rate: number;
    avg_tries: number | null;
    checks: { name: string; failures: number }[];
    hint_learners: number;
    avg_hints: number | null;
    hint_count: number;
  }[];
  questions: {
    chapter_id: string;
    chapter_number: number;
    question_id: string;
    question: string;
    answers: number;
    wrong: number;
    wrong_rate: number;
    path: string;
  }[];
  courses: { id: string; title: string }[];
};

// ------------------------------------------------------------- Blog

export type ArticleType = "erreur" | "conseil";

export type ArticleSummary = {
  slug: string;
  title: string;
  date: string; // AAAA-MM-JJ
  type: ArticleType;
  resume: string;
  cours: string;
  cours_title: string;
  icon: CourseIcon;
  chapitre: string | null;
  chapitre_title: string | null;
  tags: string[];
  auteur: string;
  raconte_par: string | null;
  minutes: number;
};

export type Article = ArticleSummary & {
  symptome: string | null;
  body: string;
  autres: ArticleSummary[];
};

export type BlogList = {
  articles: ArticleSummary[];
  cours: { id: string; title: string; icon: CourseIcon; articles: number }[];
};

