import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Exam } from "@/components/Exam";
import { getCourse, getExamInfo } from "@/lib/api";

type Props = { params: Promise<{ courseId: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const course = await getCourse((await params).courseId);
  return { title: course ? `Examen blanc · ${course.title}` : "Cours introuvable" };
}

const STATUS: Record<string, string> = { submitted: "terminé", forfeited: "annulé", in_progress: "interrompu" };

export default async function ExamPage({ params }: Props) {
  const { courseId } = await params;
  const [course, info] = await Promise.all([getCourse(courseId), getExamInfo(courseId)]);
  if (!course || !info || course.status !== "available") notFound();

  return (
    <div className="container narrow exam-page">
      <nav className="breadcrumb">
        <Link href="/">Accueil</Link> / <Link href={`/cours/${course.id}`}>{course.title}</Link>
      </nav>
      <h1>Examen blanc</h1>
      <p className="lead">
        Des questions tirées au hasard dans tout le cours, en temps limité, comme le jour de la certification. Tu
        repars avec ton score par module, pour savoir quoi revoir.
      </p>

      <Exam info={info} />

      {info.history.length > 0 && (
        <section className="exam-history">
          <h2>Tes derniers examens</h2>
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Format</th>
                <th>Résultat</th>
              </tr>
            </thead>
            <tbody>
              {info.history.map((h) => {
                const percent = h.score === null ? null : Math.round((100 * h.score) / h.max_score);
                return (
                  <tr key={h.attempt_id}>
                    <td>
                      {new Date(h.started_at).toLocaleString("fr-FR", {
                        day: "numeric",
                        month: "short",
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </td>
                    <td>{info.formats.find((f) => f.id === h.format)?.title ?? h.format}</td>
                    <td>
                      {h.status === "submitted" && percent !== null ? (
                        <span className={percent >= info.pass_percent ? "text-ok" : "text-ko"}>
                          {percent} % ({h.score}/{h.max_score})
                        </span>
                      ) : (
                        <span className="muted">{STATUS[h.status] ?? h.status}</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>
      )}
    </div>
  );
}
