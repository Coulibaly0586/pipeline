import type { Metadata } from "next";
import Link from "next/link";
import { RevisionCard } from "@/components/RevisionCard";
import { getMe, getRevision, getRevisionSummary } from "@/lib/api";
import { formatIntervals, untilReview } from "@/lib/revision";
import type { RevisionItem } from "@/lib/types";

export const metadata: Metadata = { title: "Révision" };

export default async function RevisionPage() {
  const me = await getMe();
  if (!me) {
    return (
      <div className="container narrow">
        <h1>Révision</h1>
        <p className="callout">
          <Link href="/connexion?next=/revision">Connecte-toi</Link> pour retrouver les questions que tu as ratées
          aux quiz et aux examens blancs.
        </p>
      </div>
    );
  }

  const [items, summary] = await Promise.all([getRevision(), getRevisionSummary()]);
  const intervals = summary?.intervals_days.length ? formatIntervals(summary.intervals_days) : null;
  const byChapter = new Map<string, RevisionItem[]>();
  for (const item of items) {
    const key = `${item.course_id}/${item.chapter_id}`;
    byChapter.set(key, [...(byChapter.get(key) ?? []), item]);
  }

  return (
    <div className="container narrow revision-page">
      <h1>Révision</h1>
      <p className="lead">
        Les questions ratées aux quiz et aux examens blancs reviennent ici, de plus en plus espacées
        {intervals && ` : après une bonne réponse, une question revient dans ${intervals}`}. Retrouvée à chaque fois,
        elle est maîtrisée : c&apos;est en se souvenant de plus en plus tard qu&apos;on retient.
      </p>

      {summary && summary.due + summary.scheduled + summary.mastered > 0 && (
        <ul className="revision-summary" aria-label="Où en est ta révision">
          <li>
            <strong>{summary.due}</strong> à revoir maintenant
          </li>
          <li>
            <strong>{summary.scheduled}</strong> programmée{summary.scheduled > 1 ? "s" : ""}
            {summary.next_due_at && <span className="muted"> · la prochaine {untilReview(summary.next_due_at)}</span>}
          </li>
          <li>
            <strong>{summary.mastered}</strong> maîtrisée{summary.mastered > 1 ? "s" : ""}
          </li>
        </ul>
      )}

      {items.length === 0 ? (
        <p className="callout">
          {summary && summary.scheduled > 0 ? (
            <>
              ✔ Rien à revoir aujourd&apos;hui. Reviens{" "}
              {summary.next_due_at ? untilReview(summary.next_due_at) : "plus tard"} : {summary.scheduled} question
              {summary.scheduled > 1 ? "s t'attendent" : " t'attend"} pour un rappel.
            </>
          ) : (
            <>
              ✔ Rien à revoir pour l&apos;instant. Passe des quiz ou un{" "}
              <Link href="/cours/docker-dca/examen">examen blanc</Link> : tes erreurs arriveront ici.
            </>
          )}
        </p>
      ) : (
        <>
          <p className="muted">
            {items.length} question{items.length > 1 ? "s" : ""} à revoir, dans {byChapter.size} chapitre
            {byChapter.size > 1 ? "s" : ""}.
          </p>
          {[...byChapter.entries()].map(([key, chapterItems]) => (
            <section key={key} className="revision-chapter">
              <h2>
                <Link href={`/cours/${chapterItems[0].course_id}/${chapterItems[0].chapter_id}`}>
                  Chapitre {String(chapterItems[0].chapter_number).padStart(2, "0")} · {chapterItems[0].chapter_title}
                </Link>
              </h2>
              <ul className="revision-list">
                {chapterItems.map((item) => (
                  <RevisionCard key={`${key}/${item.question.id}`} item={item} steps={summary?.intervals_days.length ?? null} />
                ))}
              </ul>
            </section>
          ))}
        </>
      )}
    </div>
  );
}
