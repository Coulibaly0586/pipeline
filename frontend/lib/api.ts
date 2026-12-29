// Appels à l'API FastAPI, exécutés côté serveur uniquement.
// API_URL est lue à chaque requête : http://backend:8000 dans Docker,
// http://localhost:8000 en développement local.
import "server-only";
import { cookies } from "next/headers";
import { cache } from "react";
import type {
  Activity,
  ApiResult,
  AdminCertificate,
  AdminNewsItem,
  AdminNewsSource,
  AdminOverview,
  AdminUserRow,
  AuditRow,
  ContentChanges,
  ContentProposal,
  ContentStatus,
  ContentTree,
  ContentValidation,
  CourseAnalytics,
  Paged,
  Role,
  AuthResult,
  Certificate,
  Chapter,
  ChapterFeedbackSummary,
  ChapterProgressOut,
  CourseCertificateStatus,
  CourseDetail,
  CourseSummary,
  ExamForfeitReason,
  ExamFormatId,
  ExamInfo,
  ExamResult,
  ExamStart,
  ForfeitReason,
  Me,
  NewsPage,
  QuizResult,
  QuizStart,
  RevisionFeedback,
  RevisionItem,
  RevisionSummary,
  GlossaryTerm,
  SearchHit,
  Stats,
  PublicProfile,
  Article,
  BlogList,
} from "./types";
import type { ProgressStore } from "./progress";

export type * from "./types";

export const SESSION_COOKIE = "pipeline_session";

function apiUrl(path: string): string {
  return `${process.env.API_URL ?? "http://localhost:8000"}${path}`;
}

const enc = encodeURIComponent;

/** Le jeton de session vit dans un cookie httpOnly : le JavaScript du navigateur n'y a pas accès. */
async function authHeaders(): Promise<Record<string, string>> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function get<T>(path: string, { auth = false } = {}): Promise<T | null> {
  const response = await fetch(apiUrl(path), {
    cache: "no-store",
    headers: auth ? await authHeaders() : {},
  });
  if (response.status === 404 || response.status === 401) return null;
  if (!response.ok) throw new Error(`API ${path} : HTTP ${response.status}`);
  return response.json() as Promise<T>;
}


export async function apiRequest<T>(
  method: "POST" | "PUT" | "PATCH" | "DELETE",
  path: string,
  body?: unknown,
  token?: string,
): Promise<ApiResult<T>> {
  try {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : await authHeaders()),
    };
    const response = await fetch(apiUrl(path), {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
    });
    if (!response.ok) {
      const detail = await response.json().then((j) => j.detail).catch(() => undefined);
      return { ok: false, status: response.status, detail };
    }
    const data = response.status === 204 ? undefined : await response.json();
    return { ok: true, data: data as T };
  } catch {
    return { ok: false, status: 503 };
  }
}

// ------------------------------------------------------------- Cours

/** Tout le catalogue : les cours et les mises en situation. */
export const getAllCourses = async () => (await get<CourseSummary[]>("/api/courses")) ?? [];
/** Les cours seulement (le catalogue, le parcours, l'accueil). */
export const getCourses = async () => (await getAllCourses()).filter((c) => c.kind === "cours");
/** Les mises en situation. */
export const getMissions = async () => (await getAllCourses()).filter((c) => c.kind === "mission");

export const getCourse = (courseId: string) => get<CourseDetail>(`/api/courses/${enc(courseId)}`);

export const getChapter = (courseId: string, chapterId: string) =>
  get<Chapter>(`/api/courses/${enc(courseId)}/chapters/${enc(chapterId)}`);

// ------------------------------------------------------------- Quiz

export const startQuizAttempt = (courseId: string, chapterId: string) =>
  apiRequest<QuizStart>("POST", `/api/courses/${enc(courseId)}/chapters/${enc(chapterId)}/quiz/start`);

export const submitQuizAttempt = (attemptId: string, answers: Record<string, number[]>) =>
  apiRequest<QuizResult>("POST", `/api/quiz-attempts/${enc(attemptId)}/submit`, { answers });

export const forfeitQuizAttempt = (attemptId: string, reason: ForfeitReason) =>
  apiRequest<QuizResult>("POST", `/api/quiz-attempts/${enc(attemptId)}/forfeit`, { reason });

// ------------------------------------------------------------- Examen blanc et révision

export const getExamInfo = (courseId: string) => get<ExamInfo>(`/api/courses/${enc(courseId)}/exam`, { auth: true });

export const startExamAttempt = (courseId: string, format: ExamFormatId) =>
  apiRequest<ExamStart>("POST", `/api/courses/${enc(courseId)}/exam/start`, { format });

export const submitExamAttempt = (attemptId: string, answers: Record<string, number[]>) =>
  apiRequest<ExamResult>("POST", `/api/exam-attempts/${enc(attemptId)}/submit`, { answers });

export const forfeitExamAttempt = (attemptId: string, reason: ExamForfeitReason) =>
  apiRequest<ExamResult>("POST", `/api/exam-attempts/${enc(attemptId)}/forfeit`, { reason });

export const getRevision = async () => (await get<RevisionItem[]>("/api/me/revision", { auth: true })) ?? [];

export const getRevisionSummary = () => get<RevisionSummary>("/api/me/revision/summary", { auth: true });

export const answerRevision = (courseId: string, chapterId: string, questionId: string, answer: number[]) =>
  apiRequest<RevisionFeedback>("POST", "/api/me/revision/answer", {
    course_id: courseId,
    chapter_id: chapterId,
    question_id: questionId,
    answer,
  });

// ------------------------------------------------------------- Blog

export async function getBlog(params: { type?: string; cours?: string; chapitre?: string; q?: string } = {}) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) query.set(key, value);
  return get<BlogList>(`/api/blog${query.size ? `?${query}` : ""}`);
}

export const getArticle = (slug: string) => get<Article>(`/api/blog/${enc(slug)}`);

// ------------------------------------------------------------- Actualités

export async function getNews(params: { tag?: string; source?: string; page?: number }) {
  const query = new URLSearchParams();
  if (params.tag) query.set("tag", params.tag);
  if (params.source) query.set("source", params.source);
  if (params.page && params.page > 1) query.set("page", String(params.page));
  return get<NewsPage>(`/api/news${query.size ? `?${query}` : ""}`);
}

export const revealHint = (courseId: string, chapterId: string, stepId: string, level: number) =>
  apiRequest<void>("POST", "/api/me/progress/hints", {
    course_id: courseId,
    chapter_id: chapterId,
    step_id: stepId,
    level,
  });

// ------------------------------------------------------------- Activité et certificats

export const getActivity = () => get<Activity>("/api/me/activity", { auth: true });

export const getMyCertificates = async () =>
  (await get<CourseCertificateStatus[]>("/api/me/certificates", { auth: true })) ?? [];

export const issueCertificate = (courseId: string) =>
  apiRequest<Certificate>("POST", `/api/me/certificates/${enc(courseId)}`);

// ------------------------------------------------------------- Corrigé d'un projet final
export type Corrige = { etat: "ouvert"; markdown: string } | { etat: "verrouille" } | { etat: "absent" };

/** Le corrigé n'est donné qu'une fois le projet validé (403 avant, 401 sans connexion). */
export async function getCorrige(courseId: string, chapterId: string): Promise<Corrige> {
  const response = await fetch(apiUrl(`/api/me/corriges/${enc(courseId)}/${enc(chapterId)}`), {
    cache: "no-store",
    headers: await authHeaders(),
  });
  if (response.ok) return { etat: "ouvert", markdown: ((await response.json()) as { markdown: string }).markdown };
  return response.status === 403 ? { etat: "verrouille" } : { etat: "absent" };
}

// ------------------------------------------------------------- Profil public
export const setPublicProfile = (isPublic: boolean) =>
  apiRequest<{ public: boolean }>("PUT", "/api/me/public-profile", { public: isPublic });

/** Public : le portfolio d'un élève qui l'a activé (null sinon). */
export const getPublicProfile = (login: string) => get<PublicProfile>(`/api/public/profiles/${enc(login)}`);

/** Public : n'importe qui peut vérifier un certificat. */
export const getCertificate = (certificateId: string) => get<Certificate>(`/api/certificates/${enc(certificateId)}`);

// ------------------------------------------------------------- Administration

// Backoffice : null quand le compte n'a pas le droit (l'API répond 404)
const q = (params: Record<string, string | number | undefined>) => {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value !== undefined && value !== "") query.set(key, String(value));
  return query.size ? `?${query}` : "";
};

export const getAdminOverview = () => get<AdminOverview>("/api/admin/overview", { auth: true });
export const getAdminUsers = (params: { q?: string; role?: string; page?: number }) =>
  get<Paged<AdminUserRow>>(`/api/admin/users${q(params)}`, { auth: true });
export const getAdminUser = (id: number) => get<AdminUserRow>(`/api/admin/users/${id}`, { auth: true });
export const updateAdminUser = (id: number, body: { role?: Role; suspended?: boolean }) =>
  apiRequest<AdminUserRow>("PATCH", `/api/admin/users/${id}`, body);
export const resetAdminUserProgress = (id: number) => apiRequest<void>("DELETE", `/api/admin/users/${id}/progress`);
export const deleteAdminUser = (id: number) => apiRequest<void>("DELETE", `/api/admin/users/${id}`);

export const getAdminCertificates = () => get<AdminCertificate[]>("/api/admin/certificates", { auth: true });
export const revokeAdminCertificate = (id: string) => apiRequest<void>("DELETE", `/api/admin/certificates/${enc(id)}`);

export const getAdminNewsSources = () => get<AdminNewsSource[]>("/api/admin/news/sources", { auth: true });
export const getAdminNewsItems = (search?: string) =>
  get<AdminNewsItem[]>(`/api/admin/news/items${q({ q: search })}`, { auth: true });
export const setAdminNewsHidden = (id: number, hidden: boolean) =>
  apiRequest<AdminNewsItem>("PATCH", `/api/admin/news/items/${id}`, { hidden });
export const triggerAdminNewsFetch = () => apiRequest<{ status: string }>("POST", "/api/admin/news/fetch");

export const getAdminAudit = (params: { action?: string; page?: number }) =>
  get<Paged<AuditRow>>(`/api/admin/audit${q(params)}`, { auth: true });

export const getAnalytics = (courseId: string, days?: number) =>
  get<CourseAnalytics>(`/api/admin/analytics${q({ course_id: courseId, days })}`, { auth: true });

export const getContentStatus = () => get<ContentStatus>("/api/admin/content/status", { auth: true });
export const getContentTree = () => get<ContentTree>("/api/admin/content/tree", { auth: true });
export const getContentFile = (path: string) =>
  get<{ path: string; content: string | null }>(`/api/admin/content/file${q({ path })}`, { auth: true });
export const validateContent = (changes: ContentChanges) =>
  apiRequest<ContentValidation>("POST", "/api/admin/content/validate", { changes });
export const scaffoldChapter = (body: { course_id: string; module_index: number; chapter_id: string; title: string }) =>
  apiRequest<ContentChanges>("POST", "/api/admin/content/scaffold/chapter", body);
export const proposeContent = (body: { title: string; description: string; changes: ContentChanges }) =>
  apiRequest<ContentProposal>("POST", "/api/admin/content/proposals", body);
export const getContentProposals = () => get<ContentProposal[]>("/api/admin/content/proposals", { auth: true });


/** null pour un compte qui n'est pas administrateur (l'API répond 404). */
export const getAdminFeedback = () => get<ChapterFeedbackSummary[]>("/api/admin/feedback", { auth: true });

// ------------------------------------------------------------- Comptes

// cache() : layout et page partagent le même appel pendant une requête.
export const getMe = cache(() => get<Me>("/api/me", { auth: true }));

export const getProgress = cache(
  async () => (await get<ChapterProgressOut[]>("/api/me/progress", { auth: true })) ?? [],
);

/** La progression au format du module client lib/progress (clé « cours/chapitre »). */
export async function getProgressStore(): Promise<ProgressStore> {
  const store: ProgressStore = {};
  for (const p of await getProgress()) {
    store[`${p.course_id}/${p.chapter_id}`] = {
      steps: p.steps,
      verified: p.verified,
      bestQuiz: p.best_quiz,
      attempts24h: p.attempts_24h,
    };
  }
  return store;
}

export const getAuthConfig = async () =>
  (await get<{ github: boolean; dev: boolean }>("/api/auth/config")) ?? { github: false, dev: false };

/** null si GitHub n'est pas configuré (l'API répond 503) ou injoignable. */
export async function getGitHubAuthorizeUrl(state: string, redirectUri: string) {
  try {
    return await get<{ url: string }>(
      `/api/auth/github/url?state=${enc(state)}&redirect_uri=${enc(redirectUri)}`,
    );
  } catch {
    return null;
  }
}

export const loginWithGitHub = (code: string, redirectUri: string) =>
  apiRequest<AuthResult>("POST", "/api/auth/github", { code, redirect_uri: redirectUri });

export const loginDev = (login: string) => apiRequest<AuthResult>("POST", "/api/auth/dev", { login });

export const logout = (token: string) => apiRequest<void>("POST", "/api/auth/logout", undefined, token);

export const setStepDone = (courseId: string, chapterId: string, stepId: string, done: boolean) =>
  apiRequest<void>("PUT", "/api/me/progress/steps", {
    course_id: courseId,
    chapter_id: chapterId,
    step_id: stepId,
    done,
  });

export const importProgress = (items: { course_id: string; chapter_id: string; steps: string[] }[]) =>
  apiRequest<void>("POST", "/api/me/progress/import", { items });

export const createCliToken = () => apiRequest<{ token: string }>("POST", "/api/cli/token");

// ------------------------------------------------------------- Découverte

export async function searchCourses(query: string): Promise<SearchHit[]> {
  try {
    return (await get<SearchHit[]>(`/api/search?q=${enc(query)}`)) ?? [];
  } catch {
    return [];
  }
}

export const getStats = () => get<Stats>("/api/stats").catch(() => null);

export const getGlossary = async () => (await get<GlossaryTerm[]>("/api/glossary").catch(() => null)) ?? [];

export const sendFeedback = (courseId: string, chapterId: string, helpful: boolean, comment: string | null) =>
  apiRequest<{ status: string }>("POST", "/api/feedback", {
    course_id: courseId,
    chapter_id: chapterId,
    helpful,
    comment,
  });
