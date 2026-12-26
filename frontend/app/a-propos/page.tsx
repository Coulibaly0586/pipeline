import type { Metadata } from "next";
import Link from "next/link";
import { Icon, type IconName } from "@/components/Icon";
import { getStats } from "@/lib/api";
import { REPO_URL } from "@/lib/site";

export const metadata: Metadata = {
  title: "À propos",
  description: "Pourquoi Pipeline existe, comment la plateforme fonctionne et comment y contribuer.",
};

const PRINCIPLES: { icon: IconName; title: string; text: string }[] = [
  {
    icon: "book",
    title: "Écrit, pas filmé",
    text: "Un texte se parcourt, se relit et se copie. On lit en 5 minutes ce qu'une vidéo explique en 40.",
  },
  {
    icon: "terminal",
    title: "Un vrai projet, du début à la fin",
    text: "Chaque chapitre fait avancer le même projet fil rouge, au lieu d'exercices isolés qu'on ne relie jamais.",
  },
  {
    icon: "checkCircle",
    title: "Vérifié, pas déclaré",
    text: "La CLI pipeline check contrôle ton travail sur ta machine, et le quiz se passe en mode examen.",
  },
];

const ROADMAP: { done: boolean; title: string; text: string }[] = [
  { done: true, title: "Docker : module Installation et daemon", text: "Chapitres 02 à 09 : systemd, daemon.json, TLS, cgroups." },
  { done: true, title: "Docker : module Images et Dockerfile", text: "Chapitres 10 à 15, vérifications et quiz." },
  { done: true, title: "Docker : module Registre privé", text: "Chapitres 16 à 21 : authentification, versions, Cosign, TLS." },
  { done: true, title: "Docker : module Réseau", text: "Chapitres 22 à 26 : CNM, drivers, ports, DNS, diagnostic." },
  { done: true, title: "Docker : module Stockage", text: "Chapitres 27 à 31 : stockage objet, volumes, bind mounts, nettoyage." },
  { done: true, title: "Docker : module Compose, cours complet", text: "Chapitres 32 à 36 : la stack Nourri entière, healthchecks, .env, scale." },
  { done: true, title: "Comptes, progression et CLI", text: "Connexion GitHub, scores, pipeline check." },
  { done: true, title: "CI/CD et fichiers de production", text: "Tests, scan Trivy, images sur ghcr.io, Traefik." },
  { done: true, title: "Qualité continue", text: "Banc d'essai des cours, tests Playwright, Dependabot." },
  { done: true, title: "Expérience élève", text: "Lab Multipass, pipeline status / next / hint, résultats en direct." },
  { done: true, title: "Examen blanc et révision", text: "Examen chronométré façon DCA, score par module, questions ratées." },
  { done: true, title: "Observabilité", text: "Métriques Prometheus, tableau de bord Grafana, logs JSON, avis des élèves." },
  { done: true, title: "Cours Linux pour le DevOps", text: "10 chapitres : droits, systemd, SSH, pare-feu, nginx, sauvegardes." },
  { done: true, title: "Cours DevSecOps", text: "8 chapitres : secrets, SCA, SAST, images, SBOM, signature, pipeline." },
  { done: true, title: "Cours CI/CD avec GitHub Actions", text: "6 chapitres : matrice, cache, GHCR, actions épinglées, releases." },
  { done: true, title: "Cours Terraform et Kubernetes", text: "Infrastructure as code, state distant, modules ; kind et Gateway API." },
  { done: true, title: "Informations", text: "Les actualités DevOps et DevSecOps, collectées chaque matin." },
  { done: false, title: "Mise en ligne", text: "Pipeline CI/CD prêt ; reste un serveur et un domaine." },
  { done: false, title: "Plateforme sur Kubernetes", text: "Ansible, K3s, ArgoCD et supervision pour Pipeline elle-même." },
  { done: true, title: "Cours Git", text: "8 chapitres : commits, historique, annulations, branches, conflits, rebase, dépôt distant, versions." },
  { done: true, title: "Cours Ansible", text: "7 chapitres : inventaire, playbooks, templates, handlers, rôles, Vault, lint et déploiement progressif." },
  { done: true, title: "Cours Observabilité", text: "6 chapitres : Prometheus et PromQL, Grafana en code, Loki, alertes, SLO et budget d'erreur." },
  { done: true, title: "Cours GitOps", text: "5 chapitres : chart Helm, valeurs et retour arrière, Argo CD, autoréparation, promotion entre environnements." },
  { done: true, title: "Kubernetes : le module « Le cluster »", text: "3 chapitres pour la CKA : ordonnancement et maintenance des nœuds, sauvegarde et restauration d'etcd, dépannage du plan de contrôle." },
  { done: true, title: "Cours Sécurité de Kubernetes", text: "5 chapitres : Pod Security Admission, comptes de service et secrets, Kyverno, images, audit CIS." },
];

const STACK = [
  { name: "Next.js", role: "le site" },
  { name: "FastAPI", role: "l'API" },
  { name: "PostgreSQL", role: "les comptes et scores" },
  { name: "Alembic", role: "les migrations" },
  { name: "Docker", role: "toutes les images" },
  { name: "GitHub Actions", role: "tests et déploiement" },
  { name: "Trivy", role: "scan des failles" },
  { name: "Traefik", role: "HTTPS en production" },
];

export default async function AboutPage() {
  const stats = await getStats();

  return (
    <div className="container about">
      <header className="about-hero page-head">
        <span className="page-icon" aria-hidden>
          <Icon name="users" size={26} />
        </span>
        <span className="tag">À propos</span>
        <h1>Apprendre le DevOps comme on le pratique.</h1>
        <p className="lead">
          Pipeline est né d&apos;un constat d&apos;étudiant : on se perd dans les tutos. Des vidéos
          longues, des notions isolées, et jamais la certitude d&apos;avoir vraiment compris. Ici, on lit
          l&apos;essentiel, on construit un vrai projet, et une machine vérifie le résultat.
        </p>
      </header>

      <section className="grid grid-3 about-principles">
        {PRINCIPLES.map((p) => (
          <div key={p.title} className="card">
            <span className="section-icon">
              <Icon name={p.icon} />
            </span>
            <h3>{p.title}</h3>
            <p className="muted">{p.text}</p>
          </div>
        ))}
      </section>

      <section className="about-split">
        <div>
          <h2 className="section-title">
            <span className="section-icon">
              <Icon name="users" />
            </span>
            Qui est derrière
          </h2>
          <p>
            Pipeline est conçu par <strong>Seydou Coulibaly</strong>, étudiant en DevOps. Les cours
            viennent de ses propres fiches de révision, transformées en parcours pratiques.
          </p>
          <p>
            Le projet est <strong>open source</strong> : chaque cours est un fichier Markdown sur GitHub.
            Une erreur, une meilleure explication, un chapitre à proposer ? Ouvre une issue ou une pull
            request.
          </p>
          <div className="hero-actions">
            <a href={REPO_URL} className="pill" target="_blank" rel="noreferrer">
              Voir le code sur GitHub
            </a>
            <a href={`${REPO_URL}/blob/main/docs/format-cours.md`} className="pill pill-ghost" target="_blank" rel="noreferrer">
              Format des cours
            </a>
          </div>
        </div>

        <div className="card about-stack">
          <h3>Construite avec ce qu&apos;elle enseigne</h3>
          <ul>
            {STACK.map((s) => (
              <li key={s.name}>
                <strong>{s.name}</strong>
                <span className="muted">{s.role}</span>
              </li>
            ))}
          </ul>
          {stats && (
            <p className="muted about-stats">
              Aujourd&apos;hui : {stats.chapters_available} chapitres sur {stats.chapters_total} au
              programme, {stats.checks} vérifications automatiques.
            </p>
          )}
        </div>
      </section>

      <section id="feuille-de-route" className="anchor">
        <h2 className="section-title">
          <span className="section-icon">
            <Icon name="map" />
          </span>
          Feuille de route
        </h2>
        <ol className="roadmap">
          {ROADMAP.map((item) => (
            <li key={item.title} className={item.done ? "is-done" : ""}>
              <span className="roadmap-dot" aria-hidden>
                {item.done && <Icon name="check" size={12} />}
              </span>
              <div>
                <strong>{item.title}</strong>
                <span className="muted">
                  {item.done ? "Fait · " : "À venir · "}
                  {item.text}
                </span>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section className="about-cta card">
        <div>
          <h2>Prêt à pratiquer ?</h2>
          <p className="muted">Le premier chapitre prend 45 minutes. Il te faut juste une VM Linux.</p>
        </div>
        <Link href="/commencer" className="pill pill-lg">
          Commencer le cours Docker →
        </Link>
      </section>
    </div>
  );
}
