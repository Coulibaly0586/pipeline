import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { formatDuration } from "@/components/CourseCard";
import { CourseIcon } from "@/components/CourseIcon";
import { Icon } from "@/components/Icon";
import { MissionBrief } from "@/components/MissionBrief";
import { ChapterBadge, CourseProgress, CourseStart } from "@/components/progress/CourseProgress";
import { getCourse, getCourses } from "@/lib/api";
import { CODESPACES_URL, OG_BASE, siteUrl } from "@/lib/site";
import { isChapter, type ChapterSummary, type CourseDetail } from "@/lib/types";

type Props = { params: Promise<{ courseId: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const course = await getCourse((await params).courseId);
  if (!course) return { title: "Cours introuvable" };
  const path = `/cours/${course.id}`;
  return {
    title: course.title,
    description: course.description,
    alternates: { canonical: path },
    openGraph: { ...OG_BASE, type: "website", title: course.title, description: course.description, url: path },
  };
}

/** Données structurées schema.org « Course » (résultats enrichis des moteurs de recherche). */
function courseJsonLd(course: CourseDetail, chapters: ChapterSummary[]) {
  const url = `${siteUrl()}/cours/${course.id}`;
  return {
    "@context": "https://schema.org",
    "@type": "Course",
    name: course.title,
    description: course.description,
    url,
    inLanguage: "fr",
    educationalLevel: course.level,
    isAccessibleForFree: true,
    provider: { "@type": "Organization", name: "Pipeline", sameAs: siteUrl() },
    offers: [{ "@type": "Offer", category: "Gratuit", price: 0, priceCurrency: "EUR" }],
    hasCourseInstance: [
      {
        "@type": "CourseInstance",
        courseMode: "Online",
        courseWorkload: `PT${Math.max(1, Math.round(course.duration_minutes / 60))}H`,
      },
    ],
    syllabusSections: chapters.map((chapter) => ({
      "@type": "Syllabus",
      name: `${pad(chapter.number)} · ${chapter.title}`,
      url: `${url}/${chapter.id}`,
      timeRequired: `PT${chapter.duration_minutes}M`,
    })),
  };
}

const pad = (n: number) => String(n).padStart(2, "0");

// « < » échappé en unicode dans le JSON-LD : un texte de cours ne peut pas fermer la balise script
const LT_ESCAPED = `${String.fromCharCode(92)}u003c`;

export default async function CoursePage({ params }: Props) {
  const course = await getCourse((await params).courseId);
  if (!course) notFound();
  const mission = course.kind === "mission";
  const catalogue = mission ? await getCourses() : [];
  const available = course.status === "available";
  const chapters = course.modules.flatMap((module) => module.entries).filter(isChapter);
  const firstChapter = chapters[0];

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(courseJsonLd(course, chapters)).replace(/</g, LT_ESCAPED) }}
      />
      <section className={`course-hero tone-${course.icon}`}>
        <div className="course-hero-inner">
          <nav className="breadcrumb">
            <Link href="/">Accueil</Link> /{" "}
            {mission ? <Link href="/missions">Mises en situation</Link> : <Link href="/cours">Cours</Link>}
          </nav>
          <div className="course-hero-title">
            <span className="course-hero-icon">
              <CourseIcon name={course.icon} size={40} />
            </span>
            <div>
              <span className="tag">{mission ? `Mise en situation · ${course.level}` : course.level}</span>
              {!available && <span className="badge badge-soon">Bientôt</span>}
              <h1>{course.title}</h1>
            </div>
          </div>
          <p className="lead">{course.description}</p>
          {firstChapter && (
            <div className="hero-actions">
              <CourseStart
                courseId={course.id}
                chapters={chapters.map((c) => ({
                  id: c.id,
                  number: c.number,
                  title: c.title,
                  step_count: c.step_count,
                  has_quiz: c.quiz_points > 0,
                }))}
              />
              {available && !mission && (
                <Link href={`/cours/${course.id}/examen`} className="pill pill-ghost">
                  Examen blanc
                </Link>
              )}
              {available && course.codespaces && (
                <a href={CODESPACES_URL} className="pill pill-ghost" target="_blank" rel="noopener noreferrer">
                  <Icon name="terminal" size={16} /> Ouvrir dans Codespaces
                </a>
              )}
            </div>
          )}
          {available && (
            <CourseProgress
              courseId={course.id}
              chapters={chapters.map((c) => ({
                id: c.id,
                step_count: c.step_count,
                has_quiz: c.quiz_points > 0,
              }))}
            />
          )}
          <dl className="stats">
            <div>
              <dt>Modules</dt>
              <dd>{course.module_count}</dd>
            </div>
            <div>
              <dt>{mission ? "Jalons" : "Chapitres"}</dt>
              <dd>
                {course.chapter_count}
                <small>/{course.total_chapters} disponibles</small>
              </dd>
            </div>
            {available && (
              <div>
                <dt>Durée disponible</dt>
                <dd>{formatDuration(course.duration_minutes)}</dd>
              </div>
            )}
            <div>
              <dt>{mission ? "L'entreprise" : "Fil rouge"}</dt>
              <dd className="stats-text">{mission && course.mission ? course.mission.entreprise : course.fil_rouge}</dd>
            </div>
          </dl>
        </div>
      </section>

      {course.mission && (
        <div className="container">
          <MissionBrief mission={course.mission} courses={catalogue} />
        </div>
      )}

      <div className="container course-layout">
        <aside className="course-sidebar">
          <h2>Programme</h2>
          <ol>
            {course.modules.map((module) => {
              const ready = module.entries.filter(isChapter).length;
              return (
                <li key={module.number}>
                  <a href={`#module-${module.number}`}>
                    <span className="sidebar-num">{module.number}</span>
                    <span className="sidebar-title">{module.title}</span>
                    {ready > 0 && <span className="dot" title={`${ready} disponible(s)`} />}
                  </a>
                </li>
              );
            })}
          </ol>
          {available && (
            <p className="muted sidebar-workdir">
              Dossier de travail : <code>{course.workdir}</code>
            </p>
          )}
          {available && course.codespaces && (
            <div className="muted sidebar-codespaces">
              <p>
                <strong>Sans rien installer</strong> : ce cours se suit aussi dans{" "}
                <a href={CODESPACES_URL} target="_blank" rel="noopener noreferrer">
                  GitHub Codespaces
                </a>
                , un terminal dans le navigateur avec Docker et la CLI <code>pipeline</code>. Environ 60 h gratuites par
                mois avec un compte GitHub.
              </p>
              {course.codespaces_note && <p>{course.codespaces_note}</p>}
            </div>
          )}
        </aside>

        <div className="modules">
          {course.modules.map((module) => {
            const ready = module.entries.filter(isChapter).length;
            return (
              // Modules entièrement à venir : repliés pour laisser voir ce qui est disponible
              <details
                key={module.number}
                id={`module-${module.number}`}
                className={`card module ${ready ? "" : "is-soon"}`}
                open={ready > 0}
              >
                <summary className="module-head">
                  <span className="module-label">Module {module.number}</span>
                  <h2>{module.title}</h2>
                  <p className="muted">{module.description}</p>
                  <span className="course-meta">
                    {module.entries.length} {mission ? "jalon" : "chapitre"}
                    {module.entries.length > 1 ? "s" : ""}
                    {ready > 0 ? ` · ${ready} disponible${ready > 1 ? "s" : ""}` : " · bientôt"}
                  </span>
                  <Icon name="chevron" size={18} className="module-chevron" />
                </summary>
                <ol className="lesson-list">
                  {module.entries.map((entry) =>
                    isChapter(entry) ? (
                      <li key={entry.id}>
                        <Link href={`/cours/${course.id}/${entry.id}`} className="lesson is-ready">
                          <span className="lesson-num">{pad(entry.number)}</span>
                          <span className="lesson-title">
                            {entry.title}
                            {entry.projet && <span className="project-badge is-small">Projet final</span>}
                          </span>
                          <ChapterBadge
                            courseId={course.id}
                            chapterId={entry.id}
                            stepCount={entry.step_count}
                            quizPoints={entry.quiz_points > 0 ? entry.quiz_points : null}
                          />
                          <span className="lesson-meta">
                            <Icon name="clock" size={14} /> {entry.duration_minutes} min · {entry.max_score} pts
                          </span>
                          <Icon name="arrowRight" size={16} className="lesson-go" />
                        </Link>
                      </li>
                    ) : (
                      <li key={entry.title}>
                        <div className="lesson is-soon">
                          <span className="lesson-num">
                            <Icon name="lock" size={14} />
                          </span>
                          <span className="lesson-title">{entry.title}</span>
                          <span className="lesson-meta">Bientôt</span>
                        </div>
                      </li>
                    ),
                  )}
                </ol>
              </details>
            );
          })}
        </div>
      </div>
    </>
  );
}
