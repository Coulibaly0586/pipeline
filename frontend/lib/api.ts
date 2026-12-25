// Appels à l'API FastAPI, exécutés côté serveur uniquement.
// API_URL est lue à chaque requête : http://backend:8000 dans Docker,
// http://localhost:8000 en développement local.
import "server-only";
import { cookies } from "next/headers";
import { cache } from "react";
import type {
  Activity,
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
  GlossaryTerm,
  SearchHit,
  Stats,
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

export type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; status: number; detail?: unknown };

export async function apiRequest<T>(
  method: "POST" | "PUT",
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

export const getCourses = async () => (await get<CourseSummary[]>("/api/courses")) ?? [];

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

export const answerRevision = (courseId: string, chapterId: string, questionId: string, answer: number[]) =>
  apiRequest<RevisionFeedback>("POST", "/api/me/revision/answer", {
    course_id: courseId,
    chapter_id: chapterId,
    question_id: questionId,
    answer,
  });

// ------------------------------------------------------------- Actualités

export async function getNews(params: { tag?: string; source?: string; page?: number }) {
  const query = new URLSearchParams();
  if (params.tag) query.set("tag", params.tag);
  if (params.source) query.set("source", params.source);
  if (params.page && params.page > 1) query.set("page", String(params.page));
  return get<NewsPage>(`/api/news${query.size ? `?${query}` : ""}`);
}

// ------------------------------------------------------------- Activité et certificats

export const getActivity = () => get<Activity>("/api/me/activity", { auth: true });

export const getMyCertificates = async () =>
  (await get<CourseCertificateStatus[]>("/api/me/certificates", { auth: true })) ?? [];

export const issueCertificate = (courseId: string) =>
  apiRequest<Certificate>("POST", `/api/me/certificates/${enc(courseId)}`);

/** Public : n'importe qui peut vérifier un certificat. */
export const getCertificate = (certificateId: string) => get<Certificate>(`/api/certificates/${enc(certificateId)}`);

// ------------------------------------------------------------- Administration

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

/** État réel de la plateforme (affiché dans le pied de page). */
export async function getPlatformStatus(): Promise<"ok" | "degraded"> {
  try {
    const response = await fetch(apiUrl("/health/ready"), { cache: "no-store" });
    return response.ok ? "ok" : "degraded";
  } catch {
    return "degraded";
  }
}

export const getGlossary = async () => (await get<GlossaryTerm[]>("/api/glossary").catch(() => null)) ?? [];

export const sendFeedback = (courseId: string, chapterId: string, helpful: boolean, comment: string | null) =>
  apiRequest<{ status: string }>("POST", "/api/feedback", {
    course_id: courseId,
    chapter_id: chapterId,
    helpful,
    comment,
  });
