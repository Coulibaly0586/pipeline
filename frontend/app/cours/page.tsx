import type { Metadata } from "next";
import Link from "next/link";
import { CourseCard, formatDuration } from "@/components/CourseCard";
import { CourseIcon } from "@/components/CourseIcon";
import { Icon } from "@/components/Icon";
import { ResumeBanner } from "@/components/ResumeBanner";
import { getCourses, type CourseSummary } from "@/lib/api";
import { byDomain, byPath, CAREERS, LEARNING_PATH } from "@/lib/path";

export const metadata: Metadata = {
  title: "Cours",
  description: "Tous les cours de Pipeline, par domaine : DevOps, data et IA, cybersécurité.",
  alternates: { canonical: "/cours" },
};

const LEVELS: { id: CourseSummary["level"]; title: string; text: string }[] = [
  { id: "débutant", title: "Débutant", text: "Le terminal, Linux et Git : les fondations avant tout le reste." },
  { id: "intermédiaire", title: "Intermédiaire", text: "Conteneurs, CI/CD et infrastructure as code sur des projets réels." },
  { id: "avancé", title: "Avancé", text: "Kubernetes, sécurité et observabilité, niveau certification." },
];

// Étapes du parcours affichées d'emblée : les suivantes sont repliées, pour voir les cours sans défiler
const PATH_VISIBLE = 8;

type Props = { searchParams: Promise<{ niveau?: string; metier?: string }> };

export default async function CoursesPage({ searchParams }: Props) {
  const { niveau, metier } = await searchParams;
  const career = CAREERS.find((c) => c.id === metier) ?? CAREERS[0];
  // Les liens gardent l'autre filtre (niveau ou métier) de la page
  const href = (params: { niveau?: string; metier?: string }) => {
    const q = new URLSearchParams();
    const n = "niveau" in params ? params.niveau : niveau;
    const m = "metier" in params ? params.metier : metier;
    if (n) q.set("niveau", n);
    if (m && m !== CAREERS[0].id) q.set("metier", m);
    const s = q.toString();
    return s ? `/cours?${s}` : "/cours";
  };
  const courses = byPath(await getCourses());
  const level = LEVELS.find((l) => l.id === niveau);
  const shown = level ? courses.filter((c) => c.level === level.id) : courses;
  const domains = byDomain(shown);
  const path = LEARNING_PATH.filter((p) => career.ids.includes(p.id))
    .map((p) => ({ ...p, course: courses.find((c) => c.id === p.id) }))
    .filter(
    (p): p is typeof p & { course: CourseSummary } => p.course?.status === "available",
  );

  const step = (p: (typeof path)[number], i: number) => (
    <li key={p.id} className="path-step">
      <Link href={`/cours/${p.id}`} className="path-link">
        <span className={`path-icon tone-${p.course.icon}`} aria-hidden>
          <CourseIcon name={p.course.icon} size={18} />
        </span>
        <span className="path-num">Étape {i + 1}</span>
        <strong>{p.course.title.split(" - ")[0]}</strong>
        <span className="path-why">{p.why}</span>
        <span className="path-foot">
          <span className="course-meta">
            {p.course.chapter_count} chapitres · {formatDuration(p.course.duration_minutes)}
          </span>
          <span className="path-go">
            Voir le parcours <Icon name="chevron" size={14} />
          </span>
        </span>
      </Link>
    </li>
  );

  return (
    <div className="container home courses-page">
      <header className="page-head">
        <span className="page-icon" aria-hidden>
          <Icon name="layers" size={26} />
        </span>
        <span className="tag">Apprendre</span>
        <h1>Les cours</h1>
        <p className="lead">
          {courses.length} cours écrits, chacun avec son projet fil rouge, ses vérifications automatiques et son quiz.
          Suis le parcours conseillé, ou pioche le sujet qui t&apos;intéresse.
        </p>
      </header>

      {/* Reprendre là où l'élève s'était arrêté : juste au-dessus des cours */}
      <ResumeBanner />

        {path.length > 1 && (
          <section id="parcours" className="courses-section" aria-labelledby="parcours-titre">
            <div className="section-label">
              <h2 id="parcours-titre">
                <Icon name="route" size={18} /> {career.id === "complet" ? "Le parcours conseillé" : `Parcours : ${career.title}`}
              </h2>
              <p>
                {career.role} {path.length} cours dans l&apos;ordre,{" "}
                {formatDuration(path.reduce((total, p) => total + p.course.duration_minutes, 0))} de pratique.
              </p>
            </div>
            <nav className="tabs-nav" aria-label="Parcours par métier">
              {CAREERS.map((c) => (
                <Link
                  key={c.id}
                  href={`${href({ metier: c.id })}#parcours`}
                  aria-current={c.id === career.id ? "page" : undefined}
                  scroll={false}
                >
                  {c.title}
                  <span className="tab-count">{c.ids.length}</span>
                </Link>
              ))}
            </nav>
            <ol className="path">{path.slice(0, PATH_VISIBLE).map(step)}</ol>
            {path.length > PATH_VISIBLE && (
              <details className="path-more">
                <summary>
                  Voir les {path.length - PATH_VISIBLE} autres étapes <Icon name="chevron" size={14} />
                </summary>
                <ol className="path" start={PATH_VISIBLE + 1}>
                  {path.slice(PATH_VISIBLE).map((p, i) => step(p, i + PATH_VISIBLE))}
                </ol>
              </details>
            )}
          </section>
        )}

        <section id="cours" className="courses-section" aria-labelledby="cours-titre">
          <div className="section-label">
            <h2 id="cours-titre">
              <Icon name="layers" size={18} /> {level ? `Cours · ${level.title}` : "Tous les cours"}
            </h2>
            <p>Rangés par domaine. Va droit au tien, et filtre par niveau si tu veux.</p>
          </div>
          <nav className="tabs-nav" aria-label="Cours par domaine">
            {domains.map((d) => (
              <a key={d.id} href={`#${d.id}`}>
                {d.title}
                <span className="tab-count">{d.items.length}</span>
              </a>
            ))}
          </nav>
          <div className="level-chips" role="group" aria-label="Filtrer par niveau">
            <Link href={`${href({ niveau: undefined })}#cours`} className={`chip ${level ? "" : "is-active"}`} aria-current={level ? undefined : "page"}>
              Tous
            </Link>
            {LEVELS.map((l) => (
              <Link
                key={l.id}
                href={`${href({ niveau: niveau === l.id ? undefined : l.id })}#cours`}
                className={`chip ${niveau === l.id ? "is-active" : ""}`}
                title={l.text}
                aria-current={niveau === l.id ? "page" : undefined}
              >
                {l.title} · {courses.filter((c) => c.level === l.id).length}
              </Link>
            ))}
          </div>
        </section>

        {domains.map((d) => (
          <section key={d.id} id={d.id} className="courses-section course-domain" aria-labelledby={`${d.id}-titre`}>
            <div className="section-label">
              <h2 id={`${d.id}-titre`}>{d.title}</h2>
              <p>
                {d.text} {d.items.length} cours.
              </p>
            </div>
            <div className="grid grid-courses">
              {d.items.map((course) => (
                <CourseCard key={course.id} course={course} />
              ))}
            </div>
          </section>
        ))}
    </div>
  );
}
