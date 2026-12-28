import Link from "next/link";
import type { ArticleSummary } from "@/lib/types";
import { CourseIcon } from "./CourseIcon";

const DATE = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** « 28 décembre 2026 », depuis une date AAAA-MM-JJ. */
export const dateLabel = (iso: string) => DATE.format(new Date(`${iso}T12:00:00Z`));

export const typeLabel = (type: ArticleSummary["type"]) => (type === "erreur" ? "Erreur" : "Conseil");

/** Une carte d'article du blog : le logo du cours lié, le type, la date, le titre et le résumé. */
export function ArticleCard({ article }: { article: ArticleSummary }) {
  return (
    <Link href={`/blog/${article.slug}`} className="blog-card">
      <span className={`blog-card-icon tone-${article.icon}`} aria-hidden>
        <CourseIcon name={article.icon} size={26} />
      </span>
      <span className="blog-card-top">
        <span className={`blog-type is-${article.type}`}>{typeLabel(article.type)}</span>
        <span className="muted">{dateLabel(article.date)}</span>
      </span>
      <h3>{article.title}</h3>
      <p>{article.resume}</p>
      <span className="blog-card-foot">
        <span className="muted">
          {article.cours_title.split(" - ")[0]} · {article.minutes} min de lecture
        </span>
        <span className="blog-card-read">Lire →</span>
      </span>
    </Link>
  );
}
