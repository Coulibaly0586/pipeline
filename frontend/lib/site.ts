// Informations du projet affichées sur le site.
export const REPO_URL = "https://github.com/Coulibaly0586/pipeline";

/**
 * Lab dans GitHub Codespaces (.devcontainer/lab) : un terminal avec Docker et la CLI,
 * dans le navigateur. quickstart=1 rouvre le codespace existant au lieu d'en créer un autre.
 */
export const CODESPACES_URL = `https://codespaces.new/${REPO_URL.replace("https://github.com/", "")}?quickstart=1&devcontainer_path=${encodeURIComponent(".devcontainer/lab/devcontainer.json")}`;

/** Fichier source d'un chapitre sur GitHub, pour « Proposer une correction ». */
export const chapterSourceUrl = (courseId: string, chapterId: string) =>
  `${REPO_URL}/tree/main/courses/${courseId}/chapters/${chapterId}`;

/** Champs Open Graph communs, à répéter : Next remplace openGraph du layout, il ne le fusionne pas. */
export const OG_BASE = { siteName: "Pipeline", locale: "fr_FR" } as const;

/** URL publique du site, sans « / » final (côté serveur : lue au démarrage, pas au build). */
export const siteUrl = () => (process.env.PUBLIC_URL ?? "http://localhost:3000").replace(/\/$/, "");
