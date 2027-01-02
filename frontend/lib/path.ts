// Le parcours conseillé : chaque cours s'appuie sur les précédents (et réutilise le projet Mémo).
// Partagé par l'accueil et le pied de page.
export const LEARNING_PATH: { id: string; why: string }[] = [
  { id: "linux-essentiels", why: "Le terminal, les droits, systemd, SSH et nginx sur un vrai serveur." },
  { id: "bash", why: "Des scripts fiables : arguments, boucles, fonctions, trap, jq et des tests avec bats." },
  { id: "git", why: "Versionner, brancher, fusionner et collaborer : la base de tout le reste." },
  { id: "docker-dca", why: "Conteneuriser, composer et exploiter une application complète." },
  { id: "reseau", why: "Adresses, DNS, TCP, HTTP, TLS et pare-feu : comprendre et dépanner ce qui circule." },
  { id: "cyber-fondamentaux", why: "La cybersécurité sans prérequis : enquêter sur une intrusion, hameçonnage, risque, métiers, cadre légal, puis un premier audit." },
  { id: "nginx", why: "Le point d'entrée en production : répartition de charge, limites, cache, journaux et bascule bleu/vert sans coupure." },
  { id: "python-devops", why: "Des outils d'exploitation en Python : API, CLI, erreurs, YAML, subprocess, exporteur Prometheus et tests." },
  { id: "ml-fondamentaux", why: "Le machine learning sans prérequis : son histoire, un premier modèle de bout en bout, l'évaluation honnête, la fuite de données et l'équité." },
  { id: "postgresql", why: "Exploiter une base : rôles, sauvegardes testées, restauration à un instant, réplication, requêtes lentes, montée de version." },
  { id: "cicd-github-actions", why: "Tester, construire et publier automatiquement à chaque commit." },
  { id: "gitlab-ci", why: "La même intégration continue sur ta propre instance GitLab : runner, merge requests, registre, environnements." },
  { id: "jenkins", why: "Le Jenkins des entreprises, monté proprement : tout en code, agents, Jenkinsfile, secrets masqués, reconstruction sans un clic." },
  { id: "cyber-cryptographie", why: "Sceller, chiffrer, signer et stocker des mots de passe sans se tromper, monter une autorité TLS, et préparer le post-quantique." },
  { id: "cyber-identites", why: "Comptes, double authentification, clés d'accès, connexion unique avec Keycloak, droits temporaires et Zero Trust." },
  { id: "devsecops", why: "Secrets, dépendances, code et images : la sécurité dans le pipeline." },
  { id: "vault", why: "Un coffre-fort pour les secrets : politiques, AppRole, identifiants éphémères et audit." },
  { id: "terraform-iac", why: "Décrire l'infrastructure en code, avec un state partagé et des modules." },
  { id: "ansible", why: "Configurer et déployer sur plusieurs serveurs avec des playbooks idempotents." },
  { id: "observabilite", why: "Métriques, logs, tableaux de bord et alertes : savoir ce qui se passe en production." },
  { id: "sre", why: "Astreinte, runbooks, incidents et post-mortems : réagir quand ça casse, et apprendre." },
  { id: "mlops", why: "Un modèle de machine learning en production : entraînement reproductible, MLflow, API, barrière de promotion, dérive et réentraînement." },
  { id: "kubernetes-cka", why: "Déployer, exposer, sécuriser et dépanner sur un cluster." },
  { id: "gitops", why: "Helm et Argo CD : Git devient la seule source de vérité de ce qui tourne." },
  { id: "securite-k8s", why: "Pod Security, politiques Kyverno, images scannées et audit CIS du cluster." },
  { id: "ml-kubernetes", why: "Des modèles sur un cluster : entraînement en Jobs, mise à l'échelle sous charge, canari qui se retire seul, livraison par Git." },
];

/** Rang d'un cours dans le parcours (les cours hors parcours à la fin). */
export function pathRank(id: string): number {
  const i = LEARNING_PATH.findIndex((p) => p.id === id);
  return i === -1 ? LEARNING_PATH.length : i;
}

export const byPath = <T extends { id: string }>(items: T[]): T[] =>
  [...items].sort((a, b) => pathRank(a.id) - pathRank(b.id));

// Parcours par métier : des sous-ensembles du parcours conseillé, dans le même ordre
export type Career = { id: string; title: string; role: string; ids: string[] };
export const CAREERS: Career[] = [
  {
    id: "complet",
    title: "Parcours complet",
    role: "Tous les cours, du terminal au cluster sécurisé : la vue d'ensemble d'une plateforme moderne.",
    ids: LEARNING_PATH.map((p) => p.id),
  },
  {
    id: "devops",
    title: "Ingénieur DevOps",
    role: "Automatiser la livraison et l'exploitation : conteneurs, pipelines, infrastructure en code, Kubernetes et GitOps.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "reseau", "nginx", "cicd-github-actions", "gitlab-ci", "jenkins", "terraform-iac", "ansible", "kubernetes-cka", "gitops"],
  },
  {
    id: "devsecops",
    title: "Ingénieur DevSecOps",
    role: "Mettre la sécurité dans chaque étape : coffre-fort de secrets, dépendances, code, images, pipeline et cluster.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "reseau", "nginx", "cicd-github-actions", "devsecops", "vault", "kubernetes-cka", "securite-k8s"],
  },
  {
    id: "cybersecurite",
    title: "Ingénieur cybersécurité",
    role: "Comprendre les attaques, protéger et auditer : les bases des systèmes et du réseau, puis la sécurité du code, des secrets et du cluster.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "reseau", "cyber-fondamentaux", "nginx", "python-devops", "cyber-cryptographie", "cyber-identites", "devsecops", "vault", "kubernetes-cka", "securite-k8s"],
  },
  {
    id: "sre",
    title: "SRE / exploitation",
    role: "Garder la production fiable : serveurs, configuration, observabilité, alertes, SLO et dépannage du cluster.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "reseau", "nginx", "python-devops", "postgresql", "ansible", "observabilite", "sre", "kubernetes-cka", "gitops"],
  },
  {
    id: "mlops",
    title: "Ingénieur MLOps",
    role: "Mettre les modèles de machine learning en production et les y garder fiables : reproductibilité, registre, API, CI, surveillance et réentraînement.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "python-devops", "ml-fondamentaux", "postgresql", "cicd-github-actions", "observabilite", "mlops", "kubernetes-cka", "gitops", "ml-kubernetes"],
  },
];

// Les sections de la page des cours : chaque cours est rangé dans une seule, celle où on le cherchera
export type Domain = { id: string; title: string; text: string; ids: string[] };
export const DOMAINS: Domain[] = [
  {
    id: "devops",
    title: "DevOps",
    text: "Serveurs, conteneurs, livraison continue, infrastructure en code et Kubernetes.",
    ids: ["linux-essentiels", "bash", "git", "docker-dca", "reseau", "nginx", "python-devops", "postgresql", "cicd-github-actions", "gitlab-ci", "jenkins", "terraform-iac", "ansible", "observabilite", "sre", "kubernetes-cka", "gitops"],
  },
  {
    id: "data-ia",
    title: "Data & IA",
    text: "Le machine learning, de ses bases jusqu'aux modèles en production.",
    ids: ["ml-fondamentaux", "mlops", "ml-kubernetes"],
  },
  {
    id: "cybersecurite",
    title: "Cybersécurité",
    text: "Comprendre les attaques, protéger les données et les accès, sécuriser le code et le cluster.",
    ids: ["cyber-fondamentaux", "cyber-cryptographie", "cyber-identites", "devsecops", "vault", "securite-k8s"],
  },
];

/** Les cours rangés par section, sans section vide. Un cours oublié dans DOMAINS reste visible, dans « Autres cours ». */
export function byDomain<T extends { id: string }>(items: T[]): (Omit<Domain, "ids"> & { items: T[] })[] {
  const known = new Set(DOMAINS.flatMap((d) => d.ids));
  return [
    ...DOMAINS.map(({ ids, ...d }) => ({ ...d, items: items.filter((c) => ids.includes(c.id)) })),
    { id: "autres", title: "Autres cours", text: "Les derniers arrivés.", items: items.filter((c) => !known.has(c.id)) },
  ].filter((d) => d.items.length > 0);
}
