import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Icon } from "@/components/Icon";
import { Markdown } from "@/components/Markdown";
import { ChapterToc } from "@/components/progress/ChapterToc";
import { StepDone } from "@/components/progress/StepDone";
import { Quiz } from "@/components/Quiz";
import { FeedbackWidget } from "@/components/FeedbackWidget";
import { ArticleCard } from "@/components/ArticleCard";
import { getBlog, getChapter, getCorrige, getGlossary, getMe } from "@/lib/api";
import { chapterSourceUrl, OG_BASE } from "@/lib/site";
import { FocusMode } from "@/components/FocusMode";
import { ProgressiveHints } from "@/components/ProgressiveHints";
import { ReadingProgress } from "@/components/ReadingProgress";
import { RememberChapter } from "@/components/ResumeBanner";

type Props = { params: Promise<{ courseId: string; chapterId: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { courseId, chapterId } = await params;
  const chapter = await getChapter(courseId, chapterId);
  if (!chapter) return { title: "Chapitre introuvable" };
  const title = `${chapter.title} · ${chapter.course_title}`;
  const description =
    chapter.objectives.length > 0
      ? `Chapitre ${chapter.number} : ${chapter.objectives.join(" ; ")}`.slice(0, 300)
      : `Chapitre ${chapter.number} du cours ${chapter.course_title}, en pratique.`;
  const path = `/cours/${courseId}/${chapterId}`;
  return {
    title,
    description,
    alternates: { canonical: path },
    openGraph: { ...OG_BASE, type: "article", title, description, url: path },
  };
}

const pad = (n: number) => String(n).padStart(2, "0");

export default async function ChapterPage({ params }: Props) {
  const { courseId, chapterId } = await params;
  const [chapter, me, glossary, blog] = await Promise.all([
    getChapter(courseId, chapterId),
    getMe(),
    getGlossary(),
    getBlog({ cours: courseId, chapitre: chapterId }).catch(() => null),
  ]);
  // Mise en situation : chaque chapitre est un jalon, avec son débrief
  const jalon = chapter?.course_kind === "mission";
  // Projet final (ou jalon) : son corrigé (ou débrief), donné par l'API une fois validé
  const corrige = (chapter?.projet || jalon) && me ? await getCorrige(courseId, chapterId) : null;
  if (!chapter) notFound();
  // Partagé par tous les blocs Markdown : chaque terme n'est souligné qu'une fois par chapitre
  const seen = new Set<string>();

  return (
    <div className="container chapter-layout">
      <ReadingProgress target=".chapter-main" />
      <FocusMode />
      <RememberChapter
        courseId={courseId}
        courseTitle={chapter.course_title}
        chapterId={chapterId}
        number={chapter.number}
        title={chapter.title}
      />
      <article className="chapter-main">
        <nav className="breadcrumb">
          <Link href={`/cours/${courseId}`}>{chapter.course_title}</Link> /{" "}
          <Link href={`/cours/${courseId}#module-${chapter.module.number}`}>
            Module {chapter.module.number} · {chapter.module.title}
          </Link>
        </nav>

        <header className="chapter-header">
          <span className="chapter-number big">{pad(chapter.number)}</span>
          <div>
            <h1>{chapter.title}</h1>
            <p className="chapter-meta">
              <span>
                <Icon name="clock" size={15} /> {chapter.duration_minutes} min
              </span>
              {chapter.steps.length > 0 && <span>pratique {chapter.practice_points} pts</span>}
              {chapter.quiz_points > 0 && <span>quiz {chapter.quiz_points} pts</span>}
              {chapter.projet && (
                <span className="project-badge">
                  <Icon name="award" size={14} /> Projet final
                </span>
              )}
              {jalon && (
                <span className="project-badge">
                  <Icon name="route" size={14} /> Jalon {chapter.number}
                </span>
              )}
            </p>
          </div>
        </header>

        {chapter.projet && (
          <aside className="project-intro">
            <Icon name="award" size={22} className="project-intro-icon" />
            <div>
              <strong>Projet final : à toi de jouer, sans pas à pas.</strong>
              <p>
                Tu as un cahier des charges, pas de commandes à recopier : tout ce qu&apos;il faut a été vu dans le
                cours. Les vérifications notent le résultat, quelle que soit la façon d&apos;y arriver. Les indices
                restent là si tu bloques, et le projet terminé se montre dans un portfolio.
              </p>
            </div>
          </aside>
        )}

        {jalon && (
          <aside className="project-intro">
            <Icon name="route" size={22} className="project-intro-icon" />
            <div>
              <strong>Mise en situation : comme en entreprise.</strong>
              <p>
                On te dit ce qu&apos;on attend et comment une équipe s&apos;y prendrait, pas quelles commandes taper. Les
                vérifications notent le résultat sur ta machine ; les indices sont là si tu bloques, et le débrief
                s&apos;ouvre une fois le jalon validé.
              </p>
            </div>
          </aside>
        )}

        {chapter.objectives.length > 0 && (
          <div className="callout">
            <strong>
              {jalon ? "Ce qu'on attend de toi :" : chapter.projet ? "Ta solution doit :" : "À la fin de ce chapitre, tu sauras :"}
            </strong>
            <ul>
              {chapter.objectives.map((objective) => (
                <li key={objective}>{objective}</li>
              ))}
            </ul>
          </div>
        )}

        <section id="essentiel" className="anchor">
          <h2 className="section-title">
            <span className="section-icon">
              <Icon name="book" />
            </span>
            {jalon ? (
              "Comment on s'y prendrait en entreprise"
            ) : chapter.projet ? (
              "Le contexte"
            ) : (
              <>
                L&apos;essentiel <span className="ratio">10 %</span>
              </>
            )}
          </h2>
          <div className="card prose">
            <Markdown glossary={glossary} seen={seen}>
              {chapter.theory}
            </Markdown>
          </div>
        </section>

        {chapter.steps.length > 0 && (
        <section>
          <h2 className="section-title">
            <span className="section-icon">
              <Icon name="terminal" />
            </span>
            {jalon ? (
              "Les tâches"
            ) : chapter.projet ? (
              "Le cahier des charges"
            ) : (
              <>
                Pratique <span className="ratio">90 %</span>
              </>
            )}
          </h2>
          <ol className="steps">
            {chapter.steps.map((step, index) => (
              <li key={step.id} id={`step-${step.id}`} className={`card step anchor${step.imprevu ? " is-imprevu" : ""}`}>
                {step.imprevu && (
                  <p className="step-imprevu">
                    <Icon name="alert" size={16} /> Imprévu
                  </p>
                )}
                <div className="step-head">
                  <span className="step-index">{index + 1}</span>
                  <h3>{step.title}</h3>
                  <span className="badge">{step.points} pts</span>
                </div>
                <div className="prose">
                  <Markdown glossary={glossary} seen={seen}>
                    {step.body}
                  </Markdown>
                </div>

                {step.hints.length > 0 && (
                  <ProgressiveHints
                    courseId={courseId}
                    chapterId={chapterId}
                    stepId={step.id}
                    hints={step.hints.map((hint) => (
                      <Markdown key={hint}>{hint}</Markdown>
                    ))}
                  />
                )}

                <div className="checks">
                  <strong className="checks-title">
                  <Icon name="checkCircle" size={16} /> Ce qui sera vérifié
                </strong>
                  <ul>
                    {step.checks.map((check) => (
                      <li key={check}>{check}</li>
                    ))}
                  </ul>
                  <p className="muted">
                    Valide l&apos;étape depuis ta VM :{" "}
                    <code>
                      pipeline check {courseId} {chapter.number} {index + 1}
                    </code>{" "}
                    (<Link href="/profil?onglet=compte#cli">installer la CLI</Link>), ou coche-la toi-même.
                  </p>
                  <StepDone courseId={courseId} chapterId={chapter.id} stepId={step.id} />
                </div>
              </li>
            ))}
          </ol>
        </section>
        )}

        {(chapter.projet || jalon) && (
          <section id="corrige" className="anchor" aria-labelledby="corrige-titre">
            <h2 className="section-title" id="corrige-titre">
              <span className="section-icon">
                <Icon name={corrige?.etat === "ouvert" ? "check" : "lock"} />
              </span>
              {jalon ? "Le débrief" : "Le corrigé"}
            </h2>
            {corrige?.etat === "ouvert" ? (
              <details className="card corrige">
                <summary>{jalon ? "Jalon validé : voir le débrief" : "Projet validé : voir le corrigé"}</summary>
                <div className="prose">
                  <Markdown glossary={glossary} seen={seen}>
                    {corrige.markdown}
                  </Markdown>
                </div>
              </details>
            ) : (
              <p className="card corrige-verrouille">
                {jalon
                  ? me
                    ? "Le débrief s'ouvre quand toutes les tâches du jalon sont validées par pipeline check : la démarche commentée, et les erreurs fréquentes."
                    : "Connecte-toi et termine le jalon : le débrief s'ouvre quand toutes ses tâches sont validées par pipeline check."
                  : me
                    ? "Le corrigé s'ouvre quand toutes les étapes de ton projet sont validées par pipeline check : compare-le alors avec ta solution."
                    : "Connecte-toi et termine le projet : le corrigé s'ouvre quand toutes ses étapes sont validées par pipeline check."}
              </p>
            )}
          </section>
        )}

        {chapter.quiz && (
          <section id="quiz" className="anchor">
            <h2 className="section-title">
              <span className="section-icon">
                <Icon name="checkCircle" />
              </span>
              Quiz
            </h2>
            <Quiz
              courseId={courseId}
              chapterId={chapter.id}
              chapterNumber={chapter.number}
              questionCount={chapter.quiz.question_count}
              points={chapter.quiz.points}
              attemptsPerDay={me ? me.quiz_attempts_per_day : null}
            />
          </section>
        )}

        {blog && blog.articles.length > 0 && (
          <section className="chapter-blog" aria-labelledby="chapitre-blog">
            <h2 className="section-title" id="chapitre-blog">
              <span className="section-icon">
                <Icon name="pencil" />
              </span>
              Erreurs et conseils du blog
            </h2>
            <p className="muted">Des situations vécues sur ce sujet : le message exact, la cause, et la solution.</p>
            <div className="blog-grid">
              {blog.articles.map((article) => (
                <ArticleCard key={article.slug} article={article} />
              ))}
            </div>
          </section>
        )}

        <FeedbackWidget courseId={courseId} chapterId={chapter.id} />

        <aside className="chapter-contribute">
          <Icon name="pencil" size={16} />
          <span>
            Une erreur, une explication à améliorer ?{" "}
            <a href={chapterSourceUrl(courseId, chapter.id)} target="_blank" rel="noreferrer">
              Proposer une correction sur GitHub
            </a>
          </span>
        </aside>

        <nav className="chapter-nav" aria-label="Navigation entre chapitres">
          {chapter.previous ? (
            <Link href={`/cours/${courseId}/${chapter.previous.id}`} className="chapter-nav-link">
              <span className="muted">← {jalon ? "Jalon précédent" : "Chapitre précédent"}</span>
              <strong>
                {pad(chapter.previous.number)} · {chapter.previous.title}
              </strong>
            </Link>
          ) : (
            <span />
          )}
          {chapter.next ? (
            <Link href={`/cours/${courseId}/${chapter.next.id}`} className="chapter-nav-link is-next">
              <span className="muted">{jalon ? "Jalon suivant" : "Chapitre suivant"} →</span>
              <strong>
                {pad(chapter.next.number)} · {chapter.next.title}
              </strong>
            </Link>
          ) : (
            <Link href={`/cours/${courseId}`} className="chapter-nav-link is-next">
              <span className="muted">Fin des chapitres disponibles</span>
              <strong>Retour au programme →</strong>
            </Link>
          )}
        </nav>
      </article>

      <aside className="chapter-aside">
        <ChapterToc
          courseId={courseId}
          chapterId={chapter.id}
          steps={chapter.steps.map((s) => ({ id: s.id, title: s.title }))}
          quizPoints={chapter.quiz ? chapter.quiz.points : null}
          projet={chapter.projet}
        />
      </aside>
    </div>
  );
}
