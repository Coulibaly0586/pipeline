// Le parcours conseillé : chaque cours s'appuie sur les précédents (et réutilise le projet Mémo).
// Partagé par l'accueil et le pied de page.
export const LEARNING_PATH: { id: string; why: string }[] = [
  { id: "linux-essentiels", why: "Le terminal, les droits, systemd, SSH et nginx sur un vrai serveur." },
  { id: "git", why: "Versionner, brancher, fusionner et collaborer : la base de tout le reste." },
  { id: "docker-dca", why: "Conteneuriser, composer et exploiter une application complète." },
  { id: "cicd-github-actions", why: "Tester, construire et publier automatiquement à chaque commit." },
  { id: "devsecops", why: "Secrets, dépendances, code et images : la sécurité dans le pipeline." },
  { id: "terraform-iac", why: "Décrire l'infrastructure en code, avec un state partagé et des modules." },
  { id: "ansible", why: "Configurer et déployer sur plusieurs serveurs avec des playbooks idempotents." },
  { id: "observabilite", why: "Métriques, logs, tableaux de bord et alertes : savoir ce qui se passe en production." },
  { id: "kubernetes-cka", why: "Déployer, exposer, sécuriser et dépanner sur un cluster." },
  { id: "gitops", why: "Helm et Argo CD : Git devient la seule source de vérité de ce qui tourne." },
  { id: "securite-k8s", why: "Pod Security, politiques Kyverno, images scannées et audit CIS du cluster." },
];

/** Rang d'un cours dans le parcours (les cours hors parcours à la fin). */
export function pathRank(id: string): number {
  const i = LEARNING_PATH.findIndex((p) => p.id === id);
  return i === -1 ? LEARNING_PATH.length : i;
}

export const byPath = <T extends { id: string }>(items: T[]): T[] =>
  [...items].sort((a, b) => pathRank(a.id) - pathRank(b.id));
