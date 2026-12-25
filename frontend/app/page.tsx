import Link from "next/link";
import { CourseCard, formatDuration } from "@/components/CourseCard";
import { CourseIcon } from "@/components/CourseIcon";
import { getCourses, getNews, getStats, type CourseSummary } from "@/lib/api";

// L'ordre conseillé : chaque cours s'appuie sur les précédents (et réutilise le projet Mémo)
const PATH: { id: string; why: string }[] = [
  { id: "linux-essentiels", why: "Le terminal, les droits, systemd, SSH et nginx sur un vrai serveur." },
  { id: "docker-dca", why: "Conteneuriser, composer et exploiter une application complète." },
  { id: "cicd-github-actions", why: "Tester, construire et publier automatiquement à chaque commit." },
  { id: "devsecops", why: "Secrets, dépendances, code et images : la sécurité dans le pipeline." },
  { id: "terraform-iac", why: "Décrire l'infrastructure en code, avec un state partagé et des modules." },
  { id: "kubernetes-cka", why: "Déployer, exposer, sécuriser et dépanner sur un cluster." },
];
const rank = (id: string) => {
  const i = PATH.findIndex((p) => p.id === id);
  return i === -1 ? PATH.length : i;
};

const LEVELS: { id: CourseSummary["level"]; title: string; text: string }[] = [
  { id: "débutant", title: "Débutant", text: "Le terminal, Linux et Git : les fondations avant tout le reste." },
  { id: "intermédiaire", title: "Intermédiaire", text: "Conteneurs, CI/CD et infrastructure as code sur des projets réels." },
  { id: "avancé", title: "Avancé", text: "Kubernetes, sécurité et observabilité, niveau certification." },
];

type Props = { searchParams: Promise<{ niveau?: string }> };

export default async function HomePage({ searchParams }: Props) {
  const { niveau } = await searchParams;
  const [unsorted, stats, news] = await Promise.all([getCourses(), getStats(), getNews({})]);
  const courses = [...unsorted].sort((a, b) => rank(a.id) - rank(b.id));
  const level = LEVELS.find((l) => l.id === niveau);
  const shown = level ? courses.filter((c) => c.level === level.id) : courses;
  const path = PATH.map((p) => ({ ...p, course: courses.find((c) => c.id === p.id) })).filter(
    (p): p is typeof p & { course: CourseSummary } => p.course?.status === "available",
  );
  const first = path[0]?.course;
  const latest = news?.items.slice(0, 3) ?? [];

  return (
    <>
      <section className="hero-band">
        <div className="hero-inner">
          <div className="hero-text">
            <span className="tag">Cours DevOps en français</span>
            <h1>Du premier conteneur à la mise en prod.</h1>
            <p>
              Des cours écrits, un projet fil rouge réel et des vérifications automatiques à chaque
              étape. Tu lis peu, tu pratiques beaucoup, et tu sais exactement où tu en es.
            </p>
            <div className="hero-actions">
              <Link href={`/cours/${first?.id ?? "docker-dca"}`} className="pill pill-lg">
                Commencer par {first ? first.title.split(" pour ")[0].split(" - ")[0] : "Docker"} →
              </Link>
              <Link href={path.length > 1 ? "#parcours" : "#cours"} className="pill pill-lg pill-ghost">
                {path.length > 1 ? "Voir le parcours" : "Voir les cours"}
              </Link>
            </div>
            {stats && (
              // Chiffres calculés par l'API depuis le contenu : ils suivent les nouveaux chapitres
              <dl className="hero-stats">
                <div>
                  <dt>chapitres disponibles</dt>
                  <dd>{stats.chapters_available}</dd>
                </div>
                <div>
                  <dt>vérifications automatiques</dt>
                  <dd>{stats.checks}</dd>
                </div>
                <div>
                  <dt>questions de quiz</dt>
                  <dd>{stats.quiz_questions}</dd>
                </div>
                <div>
                  <dt>de pratique</dt>
                  <dd>{String(stats.hours).replace(".", ",")} h</dd>
                </div>
              </dl>
            )}
          </div>
          <div className="terminal" aria-hidden>
            <div className="terminal-bar">
              <i />
              <i />
              <i />
              <span>~/nourri</span>
            </div>
            <pre>
              <span className="t-prompt">$</span> pipeline check docker-dca 13{"\n"}
              <span className="t-ok">✔</span> Le Dockerfile contient 3 étapes{"\n"}
              <span className="t-ok">✔</span> L&apos;image fait moins de 300 Mo{"\n"}
              <span className="t-ok">✔</span> Le processus tourne en non-root{"\n"}
              <span className="t-ko">✘</span> Le site répond sur :3000{"\n"}
              {"  "}
              <span className="t-dim">→ indice : le conteneur est-il démarré ?</span>
              {"\n\n"}
              <span className="t-score">Score pratique : 65/80</span>
            </pre>
          </div>
        </div>
      </section>

      <div className="container">
        {path.length > 1 && (
          <section id="parcours" aria-labelledby="parcours-titre">
            <div className="section-head">
              <h2 className="section-title" id="parcours-titre">
                Le parcours conseillé
              </h2>
              <span className="muted">
                {path.length} cours ·{" "}
                {formatDuration(path.reduce((total, p) => total + p.course.duration_minutes, 0))} de pratique
              </span>
            </div>
            <ol className="path">
              {path.map((p, i) => (
                <li key={p.id} className="path-step">
                  <Link href={`/cours/${p.id}`} className="path-link">
                    <span className={`path-icon tone-${p.course.icon}`} aria-hidden>
                      <CourseIcon name={p.course.icon} size={22} />
                    </span>
                    <span className="path-num">Étape {i + 1}</span>
                    <strong>{p.course.title.split(" - ")[0]}</strong>
                    <span className="path-why">{p.why}</span>
                    <span className="course-meta">
                      {p.course.chapter_count} chapitres · {formatDuration(p.course.duration_minutes)}
                    </span>
                  </Link>
                </li>
              ))}
            </ol>
          </section>
        )}

        <section id="niveaux">
          <h2 className="section-title">Choisis ton niveau</h2>
          <div className="grid grid-3">
            {LEVELS.map((l) => (
              <Link
                key={l.id}
                href={niveau === l.id ? "/#cours" : `/?niveau=${encodeURIComponent(l.id)}#cours`}
                className={`card card-link level-card ${niveau === l.id ? "is-active" : ""}`}
              >
                <h3>{l.title}</h3>
                <p className="muted">{l.text}</p>
                <span className="course-meta">
                  {courses.filter((c) => c.level === l.id).length} cours
                </span>
              </Link>
            ))}
          </div>
        </section>

        <section id="cours">
          <div className="section-head">
            <h2 className="section-title">{level ? `Cours · ${level.title}` : "Tous les cours"}</h2>
            {level && (
              <Link href="/#cours" className="muted">
                Voir tous les cours ✕
              </Link>
            )}
          </div>
          <div className="grid grid-courses">
            {shown.map((course) => (
              <CourseCard key={course.id} course={course} />
            ))}
          </div>
        </section>

        <section id="methode">
          <h2 className="section-title">La méthode</h2>
          <div className="grid grid-3">
            <div className="method">
              <span className="method-num">10 %</span>
              <h3>Lis l&apos;essentiel</h3>
              <p className="muted">
                Une théorie courte et ciblée, avec les pièges d&apos;examen. Pas de vidéo de 40 minutes.
              </p>
            </div>
            <div className="method">
              <span className="method-num">90 %</span>
              <h3>Pratique sur un vrai projet</h3>
              <p className="muted">
                Chaque chapitre fait avancer un projet fil rouge, avec des commandes à copier et des
                indices.
              </p>
            </div>
            <div className="method">
              <span className="method-num">100</span>
              <h3>Obtiens ton score</h3>
              <p className="muted">
                Vérifications automatiques et quiz en mode examen : tu sais exactement ce que tu
                maîtrises.
              </p>
            </div>
          </div>
        </section>

        {latest.length > 0 && (
          <section id="actualites" aria-labelledby="actualites-titre">
            <div className="section-head">
              <h2 className="section-title" id="actualites-titre">
                Dernières informations
              </h2>
              <Link href="/informations" className="muted">
                Toutes les informations →
              </Link>
            </div>
            <ul className="news-teaser">
              {latest.map((item) => (
                <li key={item.id} className="card">
                  <span className="news-source">{item.source_name}</span>
                  <a href={item.url} target="_blank" rel="noopener noreferrer nofollow" lang={item.lang}>
                    {item.title}
                    <span className="sr-only"> (nouvel onglet)</span>
                  </a>
                  {item.tags.length > 0 && <span className="course-meta">{item.tags.join(" · ")}</span>}
                </li>
              ))}
            </ul>
          </section>
        )}

        <section className="feature-band">
          <div>
            <h2>Une plateforme construite avec ce qu&apos;elle enseigne</h2>
            <p>
              Pipeline tourne sur Docker, est testée et scannée par une CI GitHub Actions, et chaque
              cours est rejoué de bout en bout par un banc d&apos;essai automatique. Chaque brique de
              son infrastructure devient un cours.
            </p>
          </div>
          <ul className="stack-list">
            <li>Docker</li>
            <li>GitHub Actions</li>
            <li>Trivy</li>
            <li>Terraform</li>
            <li>Kubernetes</li>
            <li>Prometheus</li>
          </ul>
        </section>
      </div>
    </>
  );
}
