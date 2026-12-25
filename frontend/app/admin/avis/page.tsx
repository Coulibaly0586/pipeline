import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { getAdminFeedback, getMe } from "@/lib/api";

export const metadata: Metadata = { title: "Avis des élèves", robots: { index: false } };

/** Les avis « Ce chapitre t'a aidé ? », les chapitres les moins utiles en premier. */
export default async function FeedbackAdminPage() {
  const me = await getMe();
  // Pas administrateur : la page « n'existe pas », comme côté API
  if (!me?.is_admin) notFound();
  const summary = (await getAdminFeedback()) ?? [];
  const total = summary.reduce((n, s) => n + s.helpful + s.not_helpful, 0);
  const helpful = summary.reduce((n, s) => n + s.helpful, 0);

  return (
    <div className="container narrow admin-page">
      <nav className="breadcrumb">
        <Link href="/profil">Mon profil</Link> / Administration
      </nav>
      <h1>Avis des élèves</h1>
      <p className="lead">
        {total === 0
          ? "Aucun avis pour l'instant."
          : `${total} avis sur ${summary.length} chapitre${summary.length > 1 ? "s" : ""} · ${Math.round((100 * helpful) / total)} % utiles. Les chapitres à retravailler sont en tête.`}
      </p>

      <ol className="admin-feedback">
        {summary.map((s) => {
          const count = s.helpful + s.not_helpful;
          const ratio = count ? Math.round((100 * s.helpful) / count) : 0;
          return (
            <li key={`${s.course_id}/${s.chapter_id}`} className="card">
              <div className="admin-feedback-head">
                <Link href={`/cours/${s.course_id}/${s.chapter_id}`}>
                  <strong>
                    {s.chapter_number !== null ? `Ch. ${String(s.chapter_number).padStart(2, "0")} · ` : ""}
                    {s.chapter_title}
                  </strong>
                </Link>
                <span className={ratio >= 70 ? "text-ok" : "text-ko"}>
                  {ratio} % utile ({s.helpful} oui · {s.not_helpful} non)
                </span>
              </div>
              {s.comments.length > 0 && (
                <ul className="admin-comments">
                  {s.comments.map((c) => (
                    <li key={c.created_at + c.comment}>
                      <span aria-label={c.helpful ? "avis positif" : "avis négatif"}>{c.helpful ? "👍" : "👎"}</span>{" "}
                      {c.comment}{" "}
                      <span className="muted">
                        · {new Date(c.created_at).toLocaleDateString("fr-FR", { day: "numeric", month: "short" })}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
