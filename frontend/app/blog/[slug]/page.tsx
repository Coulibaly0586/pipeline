import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArticleCard, dateLabel, typeLabel } from "@/components/ArticleCard";
import { CourseIcon } from "@/components/CourseIcon";
import { Icon } from "@/components/Icon";
import { Markdown } from "@/components/Markdown";
import { getArticle, getGlossary } from "@/lib/api";

type Props = { params: Promise<{ slug: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const article = await getArticle((await params).slug);
  if (!article) return { title: "Article introuvable" };
  return {
    title: article.title,
    description: article.resume,
    openGraph: { type: "article", title: article.title, description: article.resume, publishedTime: article.date },
  };
}

export default async function ArticlePage({ params }: Props) {
  const { slug } = await params;
  const [article, glossary] = await Promise.all([getArticle(slug), getGlossary()]);
  if (!article) notFound();
  const cours = article.cours_title.split(" - ")[0];
  const suite = article.chapitre ? `/cours/${article.cours}/${article.chapitre}` : `/cours/${article.cours}`;

  return (
    <div className="container article-page">
      <nav className="breadcrumb" aria-label="Fil d'Ariane">
        <Link href="/blog">Blog</Link>
        <span aria-hidden> / </span>
        <Link href={`/blog?cours=${article.cours}`}>{cours}</Link>
      </nav>

      <article className="article">
        <header className="article-head">
          <span className={`article-icon tone-${article.icon}`} aria-hidden>
            <CourseIcon name={article.icon} size={34} />
          </span>
          <span className={`blog-type is-${article.type}`}>{typeLabel(article.type)}</span>
          <h1>{article.title}</h1>
          <p className="lead">{article.resume}</p>
          <p className="article-meta muted">
            <time dateTime={article.date}>{dateLabel(article.date)}</time> · {article.auteur}
            {article.raconte_par && <> · raconté par {article.raconte_par}</>} · {article.minutes} min de lecture
          </p>
          {article.tags.length > 0 && (
            <ul className="article-tags" aria-label="Mots-clés">
              {article.tags.map((tag) => (
                <li key={tag}>
                  <Link href={`/blog?q=${encodeURIComponent(tag)}`} className="tag">
                    {tag}
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </header>

        {article.symptome && (
          <div className="article-symptome">
            <p className="article-symptome-label">
              <Icon name="alert" size={16} /> Le message
            </p>
            <code>{article.symptome}</code>
          </div>
        )}

        <div className="prose article-body">
          <Markdown glossary={glossary} seen={new Set()}>
            {article.body}
          </Markdown>
        </div>

        <aside className={`article-suite card tone-${article.icon}`} aria-labelledby="pour-aller-plus-loin">
          <h2 id="pour-aller-plus-loin">
            <Icon name="book" size={18} /> Pour aller plus loin
          </h2>
          <p>
            {article.chapitre_title ? (
              <>
                Le chapitre <strong>« {article.chapitre_title} »</strong> du cours {cours} explique la notion, avec des
                exercices vérifiés sur ta machine.
              </>
            ) : (
              <>Le cours {cours} explique la notion, avec des exercices vérifiés sur ta machine.</>
            )}
          </p>
          <Link href={suite} className="pill">
            {article.chapitre_title ? "Ouvrir le chapitre →" : "Voir le cours →"}
          </Link>
        </aside>
      </article>

      {article.autres.length > 0 && (
        <section className="article-autres" aria-labelledby="autres-articles">
          <h2 id="autres-articles">D&apos;autres articles sur {cours}</h2>
          <div className="blog-grid">
            {article.autres.map((autre) => (
              <ArticleCard key={autre.slug} article={autre} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
