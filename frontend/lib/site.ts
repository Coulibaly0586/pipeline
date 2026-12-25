// Informations du projet affichées sur le site.
export const REPO_URL = "https://github.com/Coulibaly0586/pipeline";

/** Fichier source d'un chapitre sur GitHub, pour « Proposer une correction ». */
export const chapterSourceUrl = (courseId: string, chapterId: string) =>
  `${REPO_URL}/tree/main/courses/${courseId}/chapters/${chapterId}`;
