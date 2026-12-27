"use server";

// Server Actions : le navigateur n'appelle jamais l'API directement,
// donc pas de CORS ni d'URL d'API publique à exposer. Le jeton de session
// est lu dans le cookie httpOnly côté serveur.
import {
  deleteAdminUser,
  getContentFile,
  proposeContent,
  resetAdminUserProgress,
  revealHint,
  revokeAdminCertificate,
  scaffoldChapter,
  setAdminNewsHidden,
  triggerAdminNewsFetch,
  updateAdminUser,
  validateContent,
  type ContentChanges,
  type Role,
  answerRevision,
  createCliToken,
  forfeitExamAttempt,
  forfeitQuizAttempt,
  getMe,
  getProgressStore,
  importProgress,
  issueCertificate,
  searchCourses,
  setPublicProfile,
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

export async function setPublicProfileAction(isPublic: boolean) {
  return setPublicProfile(isPublic);
}

// ------------------------------------------------------------- Backoffice
// L'API vérifie le rôle à chaque appel : ces actions ne donnent aucun droit par elles-mêmes.

export async function updateUserAction(id: number, body: { role?: Role; suspended?: boolean }) {
  return updateAdminUser(id, body);
}

export async function resetUserProgressAction(id: number) {
  return resetAdminUserProgress(id);
}

export async function deleteUserAction(id: number) {
  return deleteAdminUser(id);
}

export async function revokeCertificateAction(id: string) {
  return revokeAdminCertificate(id);
}

export async function setNewsHiddenAction(id: number, hidden: boolean) {
  return setAdminNewsHidden(id, hidden);
}

export async function fetchNewsAction() {
  return triggerAdminNewsFetch();
}

export async function readContentFileAction(path: string) {
  return getContentFile(path);
}

export async function validateContentAction(changes: ContentChanges) {
  return validateContent(changes);
}

export async function scaffoldChapterAction(body: {
  course_id: string;
  module_index: number;
  chapter_id: string;
  title: string;
}) {
  return scaffoldChapter(body);
}

export async function proposeContentAction(body: { title: string; description: string; changes: ContentChanges }) {
  return proposeContent(body);
}

/** Mesure d'un indice révélé ; sans compte, l'API répond 401 et rien n'est enregistré. */
export async function recordHintAction(courseId: string, chapterId: string, stepId: string, level: number) {
  if (!(await getMe())) return;
  await revealHint(courseId, chapterId, stepId, level);
}
