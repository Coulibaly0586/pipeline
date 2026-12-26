// Informations du projet affichées sur le site.
export const REPO_URL = "https://github.com/Coulibaly0586/pipeline";

/** Fichier source d'un chapitre sur GitHub, pour « Proposer une correction ». */
export const chapterSourceUrl = (courseId: string, chapterId: string) =>
  `${REPO_URL}/tree/main/courses/${courseId}/chapters/${chapterId}`;

/** URL publique du site, sans « / » final (côté serveur : lue au démarrage, pas au build). */
export const siteUrl = () => (process.env.PUBLIC_URL ?? "http://localhost:3000").replace(/\/$/, "");
