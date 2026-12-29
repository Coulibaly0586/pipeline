import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { ActivityHeatmap } from "@/components/ActivityHeatmap";
import { CertificateButton } from "@/components/CertificateButton";
import { CliToken } from "@/components/CliToken";
import { CourseIcon } from "@/components/CourseIcon";
import { PublicProfileToggle } from "@/components/PublicProfileToggle";
import { SkillBadge } from "@/components/SkillBadge";
import { getActivity, getAllCourses, getCourse, getMe, getMyCertificates, getProgress, getRevisionSummary } from "@/lib/api";
import { byPath } from "@/lib/path";
import { publicUrl } from "@/lib/session";
import { isChapter } from "@/lib/types";

export const metadata: Metadata = { title: "Mon profil" };

// Les onglets du profil : chacun a sa propre adresse (/profil?onglet=…), rendue côté serveur
const TABS = [
  { id: "apercu", label: "Aperçu" },
  { id: "cours", label: "Mes cours" },
  { id: "certificats", label: "Certificats et badges" },
  { id: "examens", label: "Examens blancs" },
  { id: "compte", label: "Compte" },
] as const;
type TabId = (typeof TABS)[number]["id"];

type Props = { searchParams: Promise<{ onglet?: string }> };

const pad = (n: number) => String(n).padStart(2, "0");
const plural = (n: number) => (n > 1 ? "s" : "");
const tabHref = (id: TabId) => (id === "apercu" ? "/profil" : `/profil?onglet=${id}`);

export default async function ProfilePage({ searchParams }: Props) {
  const me = await getMe();
  if (!me) redirect("/connexion?next=/profil");
  const { onglet } = await searchParams;
  const tab: TabId = TABS.some((t) => t.id === onglet) ? (onglet as TabId) : "apercu";

  const [progress, revision, activity, certificates] = await Promise.all([
    getProgress(),
    getRevisionSummary(),
    getActivity(),
    getMyCertificates(),
  ]);
  const byChapter = new Map(progress.map((p) => [`${p.course_id}/${p.chapter_id}`, p]));
  const available = byPath((await getAllCourses()).filter((c) => c.status === "available"));
  const courses = (await Promise.all(available.map((c) => getCourse(c.id)))).filter((c) => c !== null);

  // Chaque chapitre de chaque cours, avec la progression de l'élève
  const all = courses.flatMap((course) =>
    course.modules
      .flatMap((m) => m.entries)
      .filter(isChapter)
      .map((chapter) => ({ course, chapter, p: byChapter.get(`${course.id}/${chapter.id}`) })),
  );
  type Entry = (typeof all)[number];
  const isDone = ({ chapter, p }: Entry) =>
    (p?.steps.length ?? 0) >= chapter.step_count && (chapter.quiz_points === 0 || p?.best_quiz != null);
  const started = (courseId: string) => all.some((e) => e.course.id === courseId && e.p);
  const finishedChapters = all.filter(isDone).length;
  const verifiedSteps = progress.reduce((total, p) => total + p.verified.length, 0);
  const startedCourse = courses.find((c) => started(c.id) && all.some((e) => e.course.id === c.id && !isDone(e)));
  const nextUp = startedCourse
    ? all.find((e) => e.course.id === startedCourse.id && !isDone(e))
    : all.find((e) => !isDone(e));
  const certificateOf = new Map(certificates.map((c) => [c.course_id, c]));
  const earnedCertificates = certificates.filter((c) => c.certificate_id).length;

  // Progression d'un cours : étapes faites, score indicatif, prochain chapitre
  const courseStats = (courseId: string) => {
    const entries = all.filter((e) => e.course.id === courseId);
    let score = 0;
    let max = 0;
    let doneSteps = 0;
    let totalSteps = 0;
    for (const { chapter, p } of entries) {
      const steps = Math.min(p?.steps.length ?? 0, chapter.step_count);
      const practice = chapter.max_score - chapter.quiz_points;
      // Score indicatif : points de pratique au prorata des étapes faites + meilleur quiz
      score += Math.round((practice * steps) / Math.max(chapter.step_count, 1)) + (p?.best_quiz ?? 0);
      max += chapter.max_score;
      doneSteps += steps;
      totalSteps += chapter.step_count;
    }
    const percent = totalSteps ? Math.round((doneSteps / totalSteps) * 100) : 0;
    return { entries, score, max, doneSteps, totalSteps, percent, next: entries.find((e) => !isDone(e)) };
  };
  const startedCourses = courses.filter((c) => started(c.id));
  const otherCourses = courses.filter((c) => !started(c.id));

  return (
    <div className="container narrow profile">
      <header className="profile-head card">
        {me.user.avatar_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={me.user.avatar_url} alt="" width={72} height={72} className="profile-avatar" />
        ) : (
          <span className="avatar-fallback big" aria-hidden>
            {me.user.login.slice(0, 1).toUpperCase()}
          </span>
        )}
        <div className="profile-identity">
          <h1>{me.user.name ?? me.user.login}</h1>
          <p className="muted">@{me.user.login}</p>
          <ul className="profile-facts" aria-label="En bref">
            <li>
              <strong>{startedCourses.length}</strong> cours commencé{plural(startedCourses.length)}
            </li>
            <li>
              <strong>{earnedCertificates}</strong> certificat{plural(earnedCertificates)}
            </li>
            <li>
              <strong>{activity?.streak ?? 0}</strong> jour{plural(activity?.streak ?? 0)} de suite
            </li>
          </ul>
        </div>
        <div className="profile-actions">
          {me.public_profile && (
            <Link href={`/u/${encodeURIComponent(me.user.login)}`} className="pill pill-ghost">
              Mon profil public
            </Link>
          )}
          {(me.is_admin || me.role === "editeur") && (
            <Link href={me.is_admin ? "/admin" : "/admin/contenu"} className="pill pill-ghost">
              Backoffice
            </Link>
          )}
          <form method="post" action="/auth/logout" className="logout-form">
            <button type="submit" className="pill pill-ghost">
              Se déconnecter
            </button>
          </form>
        </div>
      </header>

      <nav className="profile-tabs" aria-label="Sections du profil">
        {TABS.map((t) => (
          <Link key={t.id} href={tabHref(t.id)} aria-current={t.id === tab ? "page" : undefined}>
            {t.label}
            {t.id === "cours" && startedCourses.length > 0 && <span className="tab-count">{startedCourses.length}</span>}
            {t.id === "certificats" && <span className="tab-count">{earnedCertificates}/{courses.length}</span>}
          </Link>
        ))}
      </nav>

      {tab === "apercu" && (
        <>
          <section className="card dashboard" aria-labelledby="tableau-de-bord">
            <h2 id="tableau-de-bord">Tableau de bord</h2>
            <dl className="dashboard-stats">
              <div>
                <dt>Chapitres terminés</dt>
                <dd>
                  {finishedChapters}
                  <small>/{all.length}</small>
                </dd>
              </div>
              <div>
                <dt>Étapes validées par pipeline check</dt>
                <dd>{verifiedSteps}</dd>
              </div>
              <div>
                <dt>Série en cours</dt>
                <dd>
                  {activity?.streak ?? 0}
                  <small> jour{plural(activity?.streak ?? 0)}</small>
                </dd>
              </div>
              <div>
                <dt>Meilleure série</dt>
                <dd>
                  {activity?.best_streak ?? 0}
                  <small> jour{plural(activity?.best_streak ?? 0)}</small>
                </dd>
              </div>
            </dl>
            <div className="dashboard-row">
              {activity && (
                <div className="dashboard-activity">
                  <h3>Activité des 12 dernières semaines</h3>
                  <ActivityHeatmap days={activity.days} today={activity.today} />
                  <p className="muted dashboard-hint">
                    {activity.streak > 0
                      ? "Continue aujourd’hui pour prolonger ta série."
                      : "Fais une étape ou un quiz aujourd’hui pour lancer une série."}
                  </p>
                </div>
              )}
              {nextUp && (
                <Link href={`/cours/${nextUp.course.id}/${nextUp.chapter.id}`} className="next-up">
                  <span className="resume-label">
                    {progress.length > 0 ? "Prochain chapitre conseillé" : "Pour commencer"}
                  </span>
                  <strong>
                    {pad(nextUp.chapter.number)} · {nextUp.chapter.title}
                  </strong>
                  <span className="muted">{nextUp.course.title}</span>
                  <span className="next-up-cta">Y aller →</span>
                </Link>
              )}
            </div>
          </section>

          <section aria-labelledby="en-cours">
            <div className="profile-section-head">
              <h2 id="en-cours">Tes cours en cours</h2>
              {startedCourses.length > 0 && <Link href={tabHref("cours")}>Tout le détail →</Link>}
            </div>
            {startedCourses.length === 0 ? (
              <p className="card profile-empty">
                Tu n&apos;as pas encore commencé de cours. <Link href="/cours">Choisis-en un</Link> : le parcours
                conseillé commence par Linux.
              </p>
            ) : (
              <ul className="profile-current">
                {startedCourses.map((course) => {
                  const s = courseStats(course.id);
                  return (
                    <li key={course.id} className={`card tone-${course.icon}`}>
                      <span className="profile-current-icon">
                        <CourseIcon name={course.icon} size={28} />
                      </span>
                      <div className="profile-current-body">
                        <strong>{course.title}</strong>
                        <span className="muted">
                          {s.doneSteps}/{s.totalSteps} étapes · {s.percent} %
                        </span>
                        <div className="progress" aria-hidden>
                          <div className="progress-bar" style={{ width: `${s.percent}%` }} />
                        </div>
                      </div>
                      {s.next ? (
                        <Link href={`/cours/${course.id}/${s.next.chapter.id}`} className="pill">
                          Continuer<span className="sr-only"> {course.title}</span>
                        </Link>
                      ) : (
                        <span className="badge">Terminé</span>
                      )}
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          <Link href="/revision" className="card shortcut profile-revision">
            <strong>Révision</strong>
            <span className="muted">
              {!revision || revision.due + revision.scheduled === 0
                ? "Aucune question à revoir"
                : revision.due > 0
                  ? `${revision.due} question${plural(revision.due)} à revoir aujourd'hui`
                  : `Rien aujourd'hui · ${revision.scheduled} programmée${plural(revision.scheduled)}`}
            </span>
          </Link>
        </>
      )}

      {tab === "cours" && (
        <>
          {startedCourses.length === 0 && (
            <p className="card profile-empty">
              Aucun cours commencé pour l&apos;instant. <Link href="/cours">Voir les cours</Link>
            </p>
          )}
          {startedCourses.map((course) => {
            const s = courseStats(course.id);
            return (
              <details key={course.id} className="card profile-course" open>
                <summary className="profile-course-head">
                  <div>
                    {/* Pas de lien dans <summary> : il est déjà cliquable (ouvre / ferme) */}
                    <h2>{course.title}</h2>
                    <p className="muted">
                      {s.doneSteps}/{s.totalSteps} étapes · {s.percent} %
                    </p>
                  </div>
                  <span className="score-value">
                    {s.score}
                    <small>/{s.max}</small>
                  </span>
                </summary>
                <div className="progress" aria-hidden>
                  <div className="progress-bar" style={{ width: `${s.percent}%` }} />
                </div>
                <p className="profile-course-link">
                  <Link href={`/cours/${course.id}`}>Ouvrir le cours →</Link>
                </p>
                <table className="profile-table">
                  <thead>
                    <tr>
                      <th>Chapitre</th>
                      <th>Étapes</th>
                      <th>Meilleur quiz</th>
                      <th>Tentatives (24 h)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {s.entries.map(({ chapter, p }) => (
                      <tr key={chapter.id}>
                        <td>
                          <Link href={`/cours/${course.id}/${chapter.id}`}>
                            {pad(chapter.number)} · {chapter.title}
                          </Link>
                        </td>
                        <td>
                          {Math.min(p?.steps.length ?? 0, chapter.step_count)}/{chapter.step_count}
                          {p && p.verified.length > 0 && (
                            <span className="verified-count" title="validées par pipeline check">
                              {" "}
                              ✔{p.verified.length}
                            </span>
                          )}
                        </td>
                        <td>
                          {chapter.quiz_points === 0
                            ? "sans quiz"
                            : p?.best_quiz != null
                              ? `${p.best_quiz}/${chapter.quiz_points}`
                              : "-"}
                        </td>
                        <td>
                          {chapter.quiz_points === 0 ? "-" : `${p?.attempts_24h ?? 0}/${me.quiz_attempts_per_day}`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </details>
            );
          })}
          {otherCourses.length > 0 && (
            <section className="card" aria-labelledby="a-decouvrir">
              <h2 id="a-decouvrir">Pas encore commencés</h2>
              <ul className="profile-others">
                {otherCourses.map((course) => (
                  <li key={course.id} className={`tone-${course.icon}`}>
                    <Link href={`/cours/${course.id}`}>
                      <span className="profile-current-icon">
                        <CourseIcon name={course.icon} size={22} />
                      </span>
                      {course.title}
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </>
      )}

      {tab === "certificats" && (
        <>
          <section className="card certificates" aria-labelledby="certificats">
            <h2 id="certificats">Certificats</h2>
            <p className="muted">
              Un certificat par cours terminé : chaque étape <strong>validée par pipeline check</strong> et au moins{" "}
              <strong>70 % à chaque quiz</strong>. Il a une adresse publique que tout le monde peut vérifier.
            </p>
            <ul className="certificate-list">
              {courses
                .map((course) => ({ course, state: certificateOf.get(course.id) }))
                .filter((x) => x.state)
                // Obtenus d'abord, puis les plus avancés
                .sort(
                  (a, b) =>
                    Number(Boolean(b.state?.certificate_id)) - Number(Boolean(a.state?.certificate_id)) ||
                    (b.state?.validated ?? 0) / (b.state?.total || 1) - (a.state?.validated ?? 0) / (a.state?.total || 1),
                )
                .map(({ course, state }) => {
                  if (!state) return null;
                  const percent = state.total ? Math.round((state.validated / state.total) * 100) : 0;
                  return (
                    <li key={course.id} className={state.certificate_id ? "is-earned" : ""}>
                      <div className="certificate-info">
                        <strong>{course.title}</strong>
                        <span className="muted">
                          {state.validated}/{state.total} chapitres validés
                        </span>
                        {!state.certificate_id && (
                          <div className="progress" aria-hidden>
                            <div className="progress-bar" style={{ width: `${percent}%` }} />
                          </div>
                        )}
                      </div>
                      <div className="certificate-action">
                        {state.certificate_id ? (
                          <Link href={`/certificat/${state.certificate_id}`} className="pill">
                            Voir le certificat
                          </Link>
                        ) : state.eligible ? (
                          <CertificateButton courseId={course.id} />
                        ) : (
                          <span className="badge">À valider</span>
                        )}
                      </div>
                    </li>
                  );
                })}
            </ul>
          </section>

          <section className="card badges-section" aria-labelledby="badges">
            <h2 id="badges">Badges de compétences</h2>
            <p className="muted">
              Un badge par module : toutes ses étapes <strong>validées par pipeline check</strong> (pas seulement
              cochées) et au moins <strong>70 % à chaque quiz</strong>.
            </p>
            {courses.map((course) => {
              const modules = course.modules
                .map((module) => ({ module, chapters: module.entries.filter(isChapter) }))
                .filter(({ chapters }) => chapters.length > 0);
              return (
                <div key={course.id} className="badges-course">
                  <h3>{course.title}</h3>
                  <div className="badges-grid">
                    {modules.map(({ module, chapters }) => {
                      const validated = chapters.filter((chapter) => {
                        const p = byChapter.get(`${course.id}/${chapter.id}`);
                        const stepsOk = (p?.verified.length ?? 0) >= chapter.step_count;
                        const quizOk =
                          chapter.quiz_points === 0 || (p?.best_quiz ?? 0) >= chapter.quiz_points * 0.7;
                        return stepsOk && quizOk;
                      }).length;
                      return (
                        <SkillBadge
                          key={`${course.id}-${module.number}`}
                          id={`${course.id}-module-${module.number}`}
                          courseTitle={course.title}
                          moduleTitle={module.title}
                          icon={course.icon}
                          earned={validated === chapters.length}
                          owner={me.user.login}
                          progress={`${validated}/${chapters.length} chapitres validés`}
                          shareUrl={publicUrl(`/cours/${course.id}`)}
                        />
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </section>
        </>
      )}

      {tab === "examens" && (
        <section aria-labelledby="examens">
          <div className="profile-section-head">
            <h2 id="examens">Examens blancs</h2>
          </div>
          <p className="muted">
            Des questions tirées de tous les chapitres d&apos;un cours, chronométrées, comme le jour de la
            certification. Idéal pour savoir où tu en es avant de passer à la suite.
          </p>
          <ul className="profile-exams">
            {[...startedCourses, ...otherCourses].map((course) => (
              <li key={course.id}>
                <Link href={`/cours/${course.id}/examen`} className={`card shortcut tone-${course.icon}`}>
                  <span className="profile-current-icon">
                    <CourseIcon name={course.icon} size={24} />
                  </span>
                  <span>
                    <strong>{course.title}</strong>
                    <span className="muted">{started(course.id) ? "Cours commencé" : "Pas encore commencé"}</span>
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {tab === "compte" && (
        <>
          <section id="cli" className="card anchor">
            <h2>Valider tes étapes avec la CLI</h2>
            <CliToken site={publicUrl()} />
          </section>
          <section className="card profile-account" aria-labelledby="profil-public">
            <h2 id="profil-public">Profil public</h2>
            <p className="muted">
              Une page à mettre sur ton CV ou ton profil LinkedIn : tes certificats, tes projets finaux réussis et tes
              badges, tous vérifiés automatiquement.
            </p>
            <PublicProfileToggle login={me.user.login} initial={Boolean(me.public_profile)} />
          </section>
          <section className="card profile-account">
            <h2>Ton compte</h2>
            <p className="muted">
              Connecté avec GitHub en tant que <strong>@{me.user.login}</strong>. Ta progression, tes certificats et
              tes badges sont liés à ce compte.
            </p>
            <form method="post" action="/auth/logout">
              <button type="submit" className="pill pill-ghost">
                Se déconnecter
              </button>
            </form>
          </section>
        </>
      )}
    </div>
  );
}
