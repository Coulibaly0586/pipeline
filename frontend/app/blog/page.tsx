import type { Metadata } from "next";
import Link from "next/link";
import { ArticleCard } from "@/components/ArticleCard";
import { CourseIcon } from "@/components/CourseIcon";
import { Icon } from "@/components/Icon";
import { getBlog } from "@/lib/api";

export const metadata: Metadata = {
  title: "Blog",
  description:
    "Des erreurs vécues et des conseils du terrain DevOps : le message exact, la cause, la solution en quelques commandes.",
};

type Props = { searchParams: Promise<{ type?: string; cours?: string; q?: string }> };

const TYPES = [
  { id: "", label: "Tout" },
  { id: "erreur", label: "Erreurs" },
  { id: "conseil", label: "Conseils" },
];

function href(params: { type?: string; cours?: string; q?: string }) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) query.set(key, value);
  return `/blog${query.size ? `?${query}` : ""}`;
}

export default async function BlogPage({ searchParams }: Props) {
  const { type = "", cours = "", q = "" } = await searchParams;
  const blog = await getBlog({ type, cours, q });
  const articles = blog?.articles ?? [];
  const filtre = Boolean(type || cours || q);

  return (
    <div className="container blog-page">
      <header className="page-head tint-violet">
        <span className="page-icon" aria-hidden>
          <Icon name="pencil" size={26} />
        </span>
        <span className="tag">Retours de terrain</span>
        <h1>Le blog</h1>
        <p className="lead">
          Des erreurs vécues, et des conseils tirés du quotidien : le message exact, ce qui l&apos;a causé, et comment
          s&apos;en sortir en quelques commandes. Chaque article renvoie au chapitre du cours qui explique la notion.
        </p>
      </header>

      <div className="blog-layout">
        <aside className="blog-filters" aria-label="Filtres">
          <form action="/blog" className="blog-search" role="search">
            <label htmlFor="blog-q">Rechercher dans le blog</label>
            <input id="blog-q" name="q" type="search" defaultValue={q} placeholder="Un message d'erreur, un outil…" />
            {type && <input type="hidden" name="type" value={type} />}
            {cours && <input type="hidden" name="cours" value={cours} />}
          </form>

          <nav aria-label="Type d'article">
            <h2>Type</h2>
            <ul>
              {TYPES.map((t) => (
                <li key={t.id}>
                  <Link href={href({ type: t.id, cours, q })} aria-current={type === t.id ? "page" : undefined}>
                    {t.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <nav aria-label="Technologie">
            <h2>Technologie</h2>
            <ul>
              <li>
                <Link href={href({ type, q })} aria-current={!cours ? "page" : undefined}>
                  Toutes
                </Link>
              </li>
              {blog?.cours.map((c) => (
                <li key={c.id}>
                  <Link href={href({ type, cours: c.id, q })} aria-current={cours === c.id ? "page" : undefined}>
                    <span className={`blog-filter-icon tone-${c.icon}`} aria-hidden>
                      <CourseIcon name={c.icon} size={16} />
                    </span>
                    {c.title.split(" - ")[0]} <span className="muted">({c.articles})</span>
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </aside>

        <section aria-label="Articles">
          <p className="muted blog-count" aria-live="polite">
            {articles.length} article{articles.length > 1 ? "s" : ""}
            {filtre && (
              <>
                {" "}
                · <Link href="/blog">tout afficher</Link>
              </>
            )}
          </p>
          {articles.length ? (
            <div className="blog-grid">
              {articles.map((article) => (
                <ArticleCard key={article.slug} article={article} />
              ))}
            </div>
          ) : (
            <p className="card empty-state">Aucun article ne correspond. Essaie un autre mot, ou retire un filtre.</p>
          )}
        </section>
      </div>
    </div>
  );
}
