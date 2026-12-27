import type { Metadata } from "next";
import Link from "next/link";
import { Icon } from "@/components/Icon";
import { getNews } from "@/lib/api";
import type { NewsItem } from "@/lib/types";

export const metadata: Metadata = {
  title: "Veille DevOps",
  description: "Les actualités DevOps et DevSecOps du jour, collectées chaque matin depuis les sources officielles.",
};

type Props = { searchParams: Promise<{ theme?: string; source?: string; page?: string }> };

const DAY = new Intl.DateTimeFormat("fr-FR", { weekday: "long", day: "numeric", month: "long", timeZone: "Europe/Paris" });
const TIME = new Intl.DateTimeFormat("fr-FR", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Paris" });
const parisDay = (iso: string) => new Date(iso).toLocaleDateString("fr-CA", { timeZone: "Europe/Paris" });

function dayLabel(day: string): string {
  const today = parisDay(new Date().toISOString());
  const yesterday = parisDay(new Date(Date.now() - 86_400_000).toISOString());
  if (day === today) return "Aujourd'hui";
  if (day === yesterday) return "Hier";
  const label = DAY.format(new Date(`${day}T12:00:00Z`));
  return label.charAt(0).toUpperCase() + label.slice(1);
}

function href(params: { theme?: string; source?: string; page?: number }) {
  const query = new URLSearchParams();
  if (params.theme) query.set("theme", params.theme);
  if (params.source) query.set("source", params.source);
  if (params.page && params.page > 1) query.set("page", String(params.page));
  return `/veille${query.size ? `?${query}` : ""}`;
}

export default async function VeillePage({ searchParams }: Props) {
  const { theme, source, page: rawPage } = await searchParams;
  const page = Math.max(1, Number(rawPage) || 1);
  const news = await getNews({ tag: theme, source, page });

  const byDay = new Map<string, NewsItem[]>();
  for (const item of news?.items ?? []) {
    const day = parisDay(item.published_at);
    byDay.set(day, [...(byDay.get(day) ?? []), item]);
  }
  const sourceName = news?.sources.find((s) => s.id === source)?.name;

  return (
    <div className="container news-page">
      <header className="news-head page-head tint-blue">
        <span className="page-icon" aria-hidden>
          <Icon name="info" size={26} />
        </span>
        <span className="tag">Chaque matin</span>
        <h1>La veille DevOps</h1>
        <p className="lead">
          L&apos;actualité DevOps et DevSecOps : nouvelles versions des outils, failles de sécurité, annonces de
          l&apos;écosystème. Collectée chaque matin à 6 h depuis {news?.sources.length ?? "les"} sources officielles.
        </p>
        {news?.last_update && (
          <p className="muted news-updated">
            Dernière collecte : {DAY.format(new Date(news.last_update))} à {TIME.format(new Date(news.last_update))}
          </p>
        )}
      </header>

      {!news ? (
        <p className="callout">Les actualités sont momentanément indisponibles. Réessaie dans un instant.</p>
      ) : (
        <>
          <nav className="news-filters" aria-label="Filtrer par thème">
            <Link href={href({ source })} className={`chip ${!theme ? "is-active" : ""}`} aria-current={!theme ? "page" : undefined}>
              Tout
            </Link>
            {news.tags.map((t) => (
              <Link
                key={t.tag}
                href={href({ theme: t.tag, source })}
                className={`chip ${theme === t.tag ? "is-active" : ""}`}
                aria-current={theme === t.tag ? "page" : undefined}
              >
                {t.tag} <span className="chip-count">{t.count}</span>
              </Link>
            ))}
          </nav>
          {sourceName && (
            <p className="muted">
              Source : <strong>{sourceName}</strong> · <Link href={href({ theme })}>toutes les sources</Link>
            </p>
          )}

          {news.items.length === 0 ? (
            <p className="callout">Aucune actualité pour ce filtre. La prochaine collecte a lieu demain à 6 h.</p>
          ) : (
            [...byDay.entries()].map(([day, items]) => (
              <section key={day} className="news-day" aria-labelledby={`jour-${day}`}>
                <h2 id={`jour-${day}`}>{dayLabel(day)}</h2>
                <ul className="news-list">
                  {items.map((item) => (
                    <li key={item.id} className="news-item">
                      <div className="news-meta">
                        <Link href={href({ theme, source: item.source })} className="news-source">
                          {item.source_name}
                        </Link>
                        <span className="news-lang" title={item.lang === "fr" ? "Article en français" : "Article en anglais"}>
                          {item.lang.toUpperCase()}
                        </span>
                        <time dateTime={item.published_at} className="muted">
                          {TIME.format(new Date(item.published_at))}
                        </time>
                      </div>
                      <h3>
                        <a href={item.url} target="_blank" rel="noopener noreferrer nofollow">
                          {item.title}
                          <span className="sr-only"> (nouvel onglet)</span>
                        </a>
                      </h3>
                      {item.resume_fr ? (
                        <div className="news-resume">
                          <p>{item.resume_fr}</p>
                          <p className="news-resume-foot">
                            <span title="Écrit automatiquement par une IA à partir de l'article : la source fait foi">
                              Résumé automatique
                            </span>
                            <a href={item.url} target="_blank" rel="noopener noreferrer nofollow">
                              Lire la source{item.lang === "en" ? " (en anglais)" : ""} →
                              <span className="sr-only"> (nouvel onglet)</span>
                            </a>
                          </p>
                        </div>
                      ) : (
                        item.summary && <p className="news-summary">{item.summary}</p>
                      )}
                      {item.tags.length > 0 && (
                        <ul className="news-tags" aria-label="Thèmes">
                          {item.tags.map((t) => (
                            <li key={t}>
                              <Link href={href({ theme: t, source })}>{t}</Link>
                            </li>
                          ))}
                        </ul>
                      )}
                    </li>
                  ))}
                </ul>
              </section>
            ))
          )}

          {news.pages > 1 && (
            <nav className="news-pages" aria-label="Pages">
              {page > 1 && <Link href={href({ theme, source, page: page - 1 })}>← Plus récentes</Link>}
              <span className="muted">
                Page {page} sur {news.pages}
              </span>
              {page < news.pages && <Link href={href({ theme, source, page: page + 1 })}>Plus anciennes →</Link>}
            </nav>
          )}

          <p className="muted news-legal">
            Titres et extraits appartiennent à leurs éditeurs ; chaque lien mène à l&apos;article d&apos;origine.
          </p>
        </>
      )}
    </div>
  );
}
