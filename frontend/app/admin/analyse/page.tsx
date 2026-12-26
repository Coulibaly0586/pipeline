import Link from "next/link";
import { notFound } from "next/navigation";
import { getAnalytics } from "@/lib/api";

export const metadata = { title: "Analyse pédagogique" };

type Props = { searchParams: Promise<{ cours?: string; jours?: string }> };

const PERIODS = [
  { value: "", label: "Depuis le début" },
  { value: "7", label: "7 jours" },
  { value: "30", label: "30 jours" },
  { value: "90", label: "90 jours" },
];

const pad = (n: number) => String(n).padStart(2, "0");
const editLink = (path: string) => `/admin/contenu?fichier=${encodeURIComponent(path)}`;

export default async function AnalyticsPage({ searchParams }: Props) {
  const { cours = "linux-essentiels", jours = "" } = await searchParams;
  const days = Number(jours) || undefined;
  const data = await getAnalytics(cours, days);
  if (!data) notFound();

  const link = (params: { cours?: string; jours?: string }) =>
    `/admin/analyse?${new URLSearchParams({ cours: params.cours ?? cours, jours: params.jours ?? jours })}`;
  const maxStarted = Math.max(1, ...data.chapters.map((c) => c.started));
  const started = data.chapters.reduce((n, c) => n + c.started, 0);
  const completed = data.chapters.reduce((n, c) => n + c.completed, 0);
  const stuck = data.blockers.reduce((n, b) => n + b.stuck, 0);

  return (
    <>
      <h1>Analyse pédagogique</h1>
      <p className="lead">
        Où les élèves bloquent, abandonnent ou se trompent : chaque <code>pipeline check</code> est enregistré (le
        verdict et les vérifications ratées, jamais la sortie des commandes), comme chaque réponse aux quiz.
      </p>

      <nav className="chips" aria-label="Cours analysé">
        {data.courses.map((c) => (
          <Link key={c.id} href={link({ cours: c.id })} className="chip" aria-current={c.id === data.course_id ? "true" : undefined}>
            {c.title.split(" - ")[0]}
          </Link>
        ))}
      </nav>
      <nav className="chips" aria-label="Période analysée">
        {PERIODS.map((p) => (
          <Link key={p.value} href={link({ jours: p.value })} className="chip" aria-current={jours === p.value ? "true" : undefined}>
            {p.label}
          </Link>
        ))}
      </nav>

      <dl className="admin-tiles">
        <div className="admin-tile">
          <dt className="admin-tile-label">Élèves sur ce cours</dt>
          <dd>{data.learners}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Passages de pipeline check</dt>
          <dd>{data.check_attempts}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Chapitres commencés puis terminés</dt>
          <dd>{started ? `${Math.round((100 * completed) / started)} %` : "-"}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Élèves bloqués sur une étape</dt>
          <dd>{stuck}</dd>
        </div>
      </dl>

      <section className="card admin-section" aria-labelledby="entonnoir">
        <h2 id="entonnoir">Parcours chapitre par chapitre</h2>
        <p className="muted">
          Barre claire : élèves qui ont commencé le chapitre. Barre pleine : ceux qui l&apos;ont terminé (toutes les
          étapes et le quiz). Une chute brutale d&apos;un chapitre à l&apos;autre signale un abandon.
        </p>
        <ol className="funnel">
          {data.chapters.map((c) => {
            const rate = c.started ? Math.round((100 * c.completed) / c.started) : null;
            return (
              <li key={c.id}>
                <span className="funnel-label">
                  <strong>{pad(c.number)}</strong> {c.title}
                </span>
                <span
                  className="funnel-bar"
                  role="img"
                  aria-label={`${c.started} commencé${c.started > 1 ? "s" : ""}, ${c.completed} terminé${c.completed > 1 ? "s" : ""}`}
                >
                  <span className="funnel-started" style={{ width: `${(100 * c.started) / maxStarted}%` }} />
                  <span className="funnel-completed" style={{ width: `${(100 * c.completed) / maxStarted}%` }} />
                </span>
                <span className="funnel-figures">
                  {c.completed}/{c.started}
                  {rate !== null && <small className={rate < 50 ? "is-low" : ""}> {rate} %</small>}
                </span>
                <span className="funnel-feedback" title="Avis « ce chapitre t'a aidé ? »">
                  {c.feedback ? `👍 ${Math.round((100 * c.helpful) / c.feedback)} % (${c.feedback})` : ""}
                </span>
              </li>
            );
          })}
        </ol>
      </section>

      <section className="card admin-section" aria-labelledby="blocages">
        <h2 id="blocages">Étapes qui bloquent</h2>
        <p className="muted">
          {data.steps_measured === 0
            ? "Aucun passage de pipeline check sur cette période."
            : `${data.blockers.length} étape${data.blockers.length > 1 ? "s" : ""} en difficulté sur ${data.steps_measured} mesurée${data.steps_measured > 1 ? "s" : ""} : un élève bloqué, 2 essais ou plus en moyenne, un passage sur deux en échec, ou 2 indices ou plus en moyenne.`}
        </p>
        {data.blockers.length > 0 && (
          <ul className="blockers">
            {data.blockers.map((b) => (
              <li key={`${b.chapter_id}/${b.step_id}`} className={b.stuck > 0 ? "has-stuck" : ""}>
                <div className="blocker-head">
                  <strong>
                    Ch. {pad(b.chapter_number)} · étape {b.step_number} · {b.step_title}
                  </strong>
                  <span className="blocker-actions">
                    <Link href={`/cours/${data.course_id}/${b.chapter_id}`} className="muted">
                      Voir
                    </Link>
                    <Link href={editLink(b.path)} className="pill pill-sm">
                      Améliorer l&apos;étape
                    </Link>
                  </span>
                </div>
                <p className="blocker-stats">
                  {b.attempts === 0 ? (
                    <span>Aucun passage de pipeline check : seulement des indices demandés</span>
                  ) : (
                    <>
                      <span>
                        {b.stuck > 0 ? <strong>{b.stuck}</strong> : b.stuck} bloqué{b.stuck > 1 ? "s" : ""} sur {b.learners}
                      </span>
                      <span>{b.success_rate} % de réussite</span>
                      <span>
                        {b.failures} échec{b.failures > 1 ? "s" : ""} sur {b.attempts} passage{b.attempts > 1 ? "s" : ""}
                      </span>
                      {b.avg_tries !== null && <span>{String(b.avg_tries).replace(".", ",")} essai(s) pour réussir</span>}
                    </>
                  )}
                  {b.hint_learners > 0 && (
                    <span className="blocker-hints">
                      💡 {b.hint_learners} élève{b.hint_learners > 1 ? "s ont" : " a"} demandé un indice (en moyenne{" "}
                      {String(b.avg_hints).replace(".", ",")}/{b.hint_count})
                    </span>
                  )}
                </p>
                {b.checks.length > 0 && (
                  <ul className="blocker-checks">
                    {b.checks.map((check) => (
                      <li key={check.name}>
                        ✘ {check.name} <small className="muted">({check.failures})</small>
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card admin-section" aria-labelledby="questions">
        <h2 id="questions">Questions les plus ratées</h2>
        {data.questions.length === 0 ? (
          <p className="muted">Aucune mauvaise réponse sur cette période.</p>
        ) : (
          <div className="admin-table-wrap">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>Question</th>
                  <th>Chapitre</th>
                  <th>Ratée</th>
                  <th>
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {data.questions.map((question) => (
                  <tr key={`${question.chapter_id}/${question.question_id}`}>
                    <td className="admin-break">{question.question}</td>
                    <td>{pad(question.chapter_number)}</td>
                    <td>
                      <strong className={question.wrong_rate >= 50 ? "form-error" : ""}>{question.wrong_rate} %</strong>{" "}
                      <small className="muted">
                        ({question.wrong}/{question.answers}
                        {question.answers < 3 && ", peu de réponses"})
                      </small>
                    </td>
                    <td>
                      <Link href={editLink(question.path)} className="pill pill-sm pill-ghost">
                        Revoir le quiz
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
