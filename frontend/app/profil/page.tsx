import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { CliToken } from "@/components/CliToken";
import { getCourse, getCourses, getMe, getProgress } from "@/lib/api";
import { publicUrl } from "@/lib/session";
import { isChapter } from "@/lib/types";

export const metadata: Metadata = { title: "Mon profil" };

const pad = (n: number) => String(n).padStart(2, "0");

export default async function ProfilePage() {
  const me = await getMe();
  if (!me) redirect("/connexion?next=/profil");

  const progress = await getProgress();
  const byChapter = new Map(progress.map((p) => [`${p.course_id}/${p.chapter_id}`, p]));
  const available = (await getCourses()).filter((c) => c.status === "available");
  const courses = (await Promise.all(available.map((c) => getCourse(c.id)))).filter((c) => c !== null);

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
          <section key={course.id} className="card profile-course">
            <div className="profile-course-head">
              <div>
                <h2>
                  <Link href={`/cours/${course.id}`}>{course.title}</Link>
                </h2>
                <p className="muted">
                  {doneSteps}/{totalSteps} étapes · {percent} %
                </p>
              </div>
              <span className="score-value">
                {score}
                <small>/{max}</small>
              </span>
            </div>
            <div className="progress">
              <div className="progress-bar" style={{ width: `${percent}%` }} />
            </div>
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
          </section>
        );
      })}

      <section id="cli" className="card anchor">
        <h2>Valider tes étapes avec la CLI</h2>
        <CliToken site={publicUrl()} />
      </section>
    </div>
  );
}
