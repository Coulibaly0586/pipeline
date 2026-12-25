// Dernier chapitre consulté, gardé dans le navigateur pour le bouton « Reprendre » de l'accueil.
// Ce n'est qu'une commodité : si le stockage est bloqué, le bouton n'apparaît pas.

export type LastChapter = {
  courseId: string;
  courseTitle: string;
  chapterId: string;
  number: number;
  title: string;
};

export const RESUME_KEY = "pipeline:dernier-chapitre:v1";

export function readLastChapterRaw(): string | null {
  try {
    return window.localStorage.getItem(RESUME_KEY);
  } catch {
    return null;
  }
}

export function parseLastChapter(raw: string | null): LastChapter | null {
  if (!raw) return null;
  try {
    const value = JSON.parse(raw) as Partial<LastChapter>;
    if (typeof value.courseId !== "string" || typeof value.chapterId !== "string") return null;
    if (!/^[a-z0-9-]+$/.test(value.courseId) || !/^[a-z0-9-]+$/.test(value.chapterId)) return null;
    return {
      courseId: value.courseId,
      chapterId: value.chapterId,
      courseTitle: String(value.courseTitle ?? ""),
      number: Number(value.number ?? 0),
      title: String(value.title ?? ""),
    };
  } catch {
    return null;
  }
}

export function saveLastChapter(chapter: LastChapter) {
  try {
    window.localStorage.setItem(RESUME_KEY, JSON.stringify(chapter));
  } catch {
    // stockage indisponible : pas de bouton « Reprendre », rien de grave
  }
}
