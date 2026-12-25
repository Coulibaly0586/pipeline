"use server";

// Server Actions : le navigateur n'appelle jamais l'API directement,
// donc pas de CORS ni d'URL d'API publique à exposer. Le jeton de session
// est lu dans le cookie httpOnly côté serveur.
import {
  answerRevision,
  createCliToken,
  forfeitExamAttempt,
  forfeitQuizAttempt,
  getMe,
  getProgressStore,
  importProgress,
  issueCertificate,
  searchCourses,
  sendFeedback,
  setStepDone,
  startExamAttempt,
  startQuizAttempt,
  submitExamAttempt,
  submitQuizAttempt,
  type ExamForfeitReason,
  type ExamFormatId,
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

export async function startExam(courseId: string, format: ExamFormatId) {
  return startExamAttempt(courseId, format);
}

export async function submitExam(attemptId: string, answers: Record<string, number[]>) {
  return submitExamAttempt(attemptId, answers);
}

export async function forfeitExam(attemptId: string, reason: ExamForfeitReason) {
  return forfeitExamAttempt(attemptId, reason);
}

export async function answerRevisionAction(courseId: string, chapterId: string, questionId: string, answer: number[]) {
  return answerRevision(courseId, chapterId, questionId, answer);
}

export async function issueCertificateAction(courseId: string) {
  return issueCertificate(courseId);
}
