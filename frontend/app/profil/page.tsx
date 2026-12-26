import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { ActivityHeatmap } from "@/components/ActivityHeatmap";
import { CertificateButton } from "@/components/CertificateButton";
import { CliToken } from "@/components/CliToken";
import { SkillBadge } from "@/components/SkillBadge";
import { getActivity, getCourse, getCourses, getMe, getMyCertificates, getProgress, getRevisionSummary } from "@/lib/api";
import { byPath } from "@/lib/path";
import { publicUrl } from "@/lib/session";
import { isChapter } from "@/lib/types";

export const metadata: Metadata = { title: "Mon profil" };

const pad = (n: number) => String(n).padStart(2, "0");

export default async function ProfilePage() {
  const me = await getMe();
  if (!me) redirect("/connexion?next=/profil");

  const [progress, revision, activity, certificates] = await Promise.all([
    getProgress(),
    getRevisionSummary(),
    getActivity(),
    getMyCertificates(),
  ]);
  const byChapter = new Map(progress.map((p) => [`${p.course_id}/${p.chapter_id}`, p]));
  const available = byPath((await getCourses()).filter((c) => c.status === "available"));
  const courses = (await Promise.all(available.map((c) => getCourse(c.id)))).filter((c) => c !== null);

  // Chiffres du tableau de bord
  const all = courses.flatMap((course) =>
    course.modules
      .flatMap((m) => m.entries)
      .filter(isChapter)
      .map((chapter) => ({ course, chapter, p: byChapter.get(`${course.id}/${chapter.id}`) })),
  );
  const isDone = ({ chapter, p }: (typeof all)[number]) =>
    (p?.steps.length ?? 0) >= chapter.step_count && (chapter.quiz_points === 0 || p?.best_quiz != null);
  const started = (courseId: string) => all.some((e) => e.course.id === courseId && e.p);
  const finishedChapters = all.filter(isDone).length;
  const verifiedSteps = progress.reduce((total, p) => total + p.verified.length, 0);
  // Prochain chapitre : le premier inachevé du premier cours commencé (dans l'ordre du parcours)
  const startedCourse = courses.find((c) => started(c.id) && all.some((e) => e.course.id === c.id && !isDone(e)));
  const nextUp = startedCourse
    ? all.find((e) => e.course.id === startedCourse.id && !isDone(e))
    : all.find((e) => !isDone(e));
  const certificateOf = new Map(certificates.map((c) => [c.course_id, c]));
  const plural = (n: number) => (n > 1 ? "s" : "");

  return (
    <div className="container narrow">
      <header className="profile-head card">
        {me.user.avatar_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={me.user.avatar_url} alt="" width={72} height={72} className="profile-avatar" />
        ) : (
          <span className="avatar-fallback big" aria-hidden>
            {me.user.login.slice(0, 1).toUpperCase()}
          </span>
        )}
        <div>
          <h1>{me.user.name ?? me.user.login}</h1>
          <p className="muted">@{me.user.login}</p>
        </div>
        <form method="post" action="/auth/logout" className="logout-form">
          <button type="submit" className="pill pill-ghost">
            Se déconnecter
          </button>
        </form>
      </header>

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
                  ? "Continue aujourd\u2019hui pour prolonger ta série."
                  : "Fais une étape ou un quiz aujourd\u2019hui pour lancer une série."}
              </p>
            </div>
          )}
          {nextUp && (
            <Link href={`/cours/${nextUp.course.id}/${nextUp.chapter.id}`} className="next-up">
              <span className="resume-label">{progress.length > 0 ? "Prochain chapitre conseillé" : "Pour commencer"}</span>
              <strong>
                {pad(nextUp.chapter.number)} · {nextUp.chapter.title}
              </strong>
              <span className="muted">{nextUp.course.title}</span>
              <span className="next-up-cta">Y aller →</span>
            </Link>
          )}
        </div>
      </section>

      <section className="card certificates" aria-labelledby="certificats">
        <h2 id="certificats">Certificats</h2>
        <p className="muted">
          Un certificat par cours terminé : chaque étape <strong>validée par pipeline check</strong> et au
          moins <strong>70 % à chaque quiz</strong>. Il a une adresse publique que tout le monde peut vérifier.
        </p>
        <ul className="certificate-list">
          {courses.map((course) => {
            const state = certificateOf.get(course.id);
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

      <section className="profile-shortcuts">
        <Link href="/revision" className="card shortcut">
          <strong>Révision</strong>
          <span className="muted">
            {!revision || revision.due + revision.scheduled === 0
              ? "Aucune question à revoir"
              : revision.due > 0
                ? `${revision.due} question${revision.due > 1 ? "s" : ""} à revoir aujourd'hui`
                : `Rien aujourd'hui · ${revision.scheduled} programmée${revision.scheduled > 1 ? "s" : ""}`}
          </span>
        </Link>
        {(me.is_admin || me.role === "editeur") && (
          <Link href={me.is_admin ? "/admin" : "/admin/contenu"} className="card shortcut">
            <strong>Backoffice</strong>
            <span className="muted">{me.is_admin ? "Administration complète" : "Contenu des cours"}</span>
          </Link>
        )}
        {courses.map((course) => (
          <Link key={course.id} href={`/cours/${course.id}/examen`} className="card shortcut">
            <strong>Examen blanc</strong>
            <span className="muted">{course.title}</span>
          </Link>
        ))}
      </section>

      <section className="card badges-section">
        <h2>Badges de compétences</h2>
        <p className="muted">
          Un badge par module : toutes ses étapes <strong>validées par pipeline check</strong> (pas
          seulement cochées) et au moins <strong>70 % à chaque quiz</strong>.
        </p>
        <div className="badges-grid">
          {courses.flatMap((course) =>
            course.modules
              .map((module) => ({ module, chapters: module.entries.filter(isChapter) }))
              .filter(({ chapters }) => chapters.length > 0)
              .map(({ module, chapters }) => {
                const validated = chapters.filter((chapter) => {
                  const p = byChapter.get(`${course.id}/${chapter.id}`);
                  const stepsOk = (p?.verified.length ?? 0) >= chapter.step_count;
                  const quizOk = chapter.quiz_points === 0 || (p?.best_quiz ?? 0) >= chapter.quiz_points * 0.7;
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
              }),
          )}
        </div>
      </section>

      {courses.map((course) => {
        const chapters = course.modules.flatMap((m) => m.entries).filter(isChapter);
        let score = 0;
        let max = 0;
        let doneSteps = 0;
        let totalSteps = 0;
        for (const chapter of chapters) {
          const p = byChapter.get(`${course.id}/${chapter.id}`);
          const steps = Math.min(p?.steps.length ?? 0, chapter.step_count);
          const practice = chapter.max_score - chapter.quiz_points;
          // Score indicatif : points de pratique au prorata des étapes faites + meilleur quiz
          score += Math.round((practice * steps) / Math.max(chapter.step_count, 1)) + (p?.best_quiz ?? 0);
          max += chapter.max_score;
          doneSteps += steps;
          totalSteps += chapter.step_count;
        }
        const percent = totalSteps ? Math.round((doneSteps / totalSteps) * 100) : 0;

        return (
          <details key={course.id} className="card profile-course" open={started(course.id)}>
            <summary className="profile-course-head">
              <div>
                {/* Pas de lien dans <summary> : il est déjà cliquable (ouvre / ferme) */}
                <h2>{course.title}</h2>
                <p className="muted">
                  {doneSteps}/{totalSteps} étapes · {percent} %
                </p>
              </div>
              <span className="score-value">
                {score}
                <small>/{max}</small>
              </span>
            </summary>
            <div className="progress" aria-hidden>
              <div className="progress-bar" style={{ width: `${percent}%` }} />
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
                {chapters.map((chapter) => {
                  const p = byChapter.get(`${course.id}/${chapter.id}`);
                  return (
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
                      <td>{p?.best_quiz != null ? `${p.best_quiz}/${chapter.quiz_points}` : "-"}</td>
                      <td>
                        {p?.attempts_24h ?? 0}/{me.quiz_attempts_per_day}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </details>
        );
      })}

      <section id="cli" className="card anchor">
        <h2>Valider tes étapes avec la CLI</h2>
        <CliToken site={publicUrl()} />
      </section>
    </div>
  );
}
