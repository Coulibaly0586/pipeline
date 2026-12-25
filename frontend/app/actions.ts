"use server";

// Server Actions : le navigateur n'appelle jamais l'API directement,
// donc pas de CORS ni d'URL d'API publique à exposer. Le jeton de session
// est lu dans le cookie httpOnly côté serveur.
import {
  createCliToken,
  forfeitQuizAttempt,
  getMe,
  getProgressStore,
  importProgress,
  searchCourses,
  sendFeedback,
  setStepDone,
  startQuizAttempt,
  submitQuizAttempt,
  type ForfeitReason,
} from "@/lib/api";

export async function startQuiz(courseId: string, chapterId: string) {
  return startQuizAttempt(courseId, chapterId);
}

export async function submitQuiz(attemptId: string, answers: Record<string, number[]>) {
  return submitQuizAttempt(attemptId, answers);
}

export async function forfeitQuiz(attemptId: string, reason: ForfeitReason) {
  return forfeitQuizAttempt(attemptId, reason);
}

export async function setStepDoneAction(courseId: string, chapterId: string, stepId: string, done: boolean) {
  return setStepDone(courseId, chapterId, stepId, done);
}

export async function importProgressAction(
  items: { course_id: string; chapter_id: string; steps: string[] }[],
) {
  return importProgress(items);
}

/** La progression à jour (étapes validées par `pipeline check` depuis le terminal). */
export async function refreshProgressAction() {
  return (await getMe()) ? getProgressStore() : null;
}

export async function createCliTokenAction() {
  return createCliToken();
}

export async function searchAction(query: string) {
  return query.trim().length >= 2 ? searchCourses(query.trim().slice(0, 100)) : [];
}

export async function sendFeedbackAction(courseId: string, chapterId: string, helpful: boolean, comment: string) {
  return sendFeedback(courseId, chapterId, helpful, comment.trim().slice(0, 500) || null);
}
