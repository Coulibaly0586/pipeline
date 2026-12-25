import { notFound } from "next/navigation";
import { RowAction } from "@/components/admin/RowAction";
import { getAdminNewsItems, getAdminNewsSources } from "@/lib/api";
import { formatDate, formatDateTime } from "@/lib/admin";

export const metadata = { title: "Actualités" };

type Props = { searchParams: Promise<{ q?: string }> };

export default async function AdminNewsPage({ searchParams }: Props) {
  const { q = "" } = await searchParams;
  const [sources, items] = await Promise.all([getAdminNewsSources(), getAdminNewsItems(q)]);
  if (!sources || !items) notFound();
  const names = new Map(sources.map((s) => [s.id, s.name]));

  return (
    <>
      <div className="section-head">
        <h1>Actualités</h1>
        <RowAction kind="fetch-news" label="Collecter maintenant" done="Collecte lancée : environ une minute." />
      </div>
      <p className="lead">
        La collecte tourne chaque matin à 6 h. Un article masqué reste en base pour ne pas revenir à la collecte
        suivante. Les sources se règlent dans <code>backend/app/news.py</code>.
      </p>

      <section className="card admin-section">
        <h2>Sources ({sources.length})</h2>
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Source</th>
                <th>Articles</th>
                <th>Masqués</th>
                <th>Dernier passage</th>
                <th>Résultat</th>
              </tr>
            </thead>
            <tbody>
              {sources.map((s) => (
                <tr key={s.id}>
                  <td>
                    <a href={s.url} target="_blank" rel="noopener noreferrer nofollow">
                      {s.name}
                    </a>
                    {s.filtered && <span className="badge">filtrée</span>}
                    {s.lang === "fr" && <span className="badge">FR</span>}
                  </td>
                  <td>{s.items}</td>
                  <td>{s.hidden}</td>
                  <td>{s.last_run ? formatDateTime(s.last_run) : "jamais"}</td>
                  <td className={s.last_status?.startsWith("erreur") ? "form-error" : ""}>
                    {s.last_status ?? "-"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="card admin-section">
        <div className="section-head">
          <h2>Articles récents</h2>
          <form role="search" className="admin-filters">
            <label>
              <span className="sr-only">Rechercher un article</span>
              <input type="search" name="q" defaultValue={q} placeholder="Titre" />
            </label>
            <button type="submit" className="pill pill-ghost">
              Chercher
            </button>
          </form>
        </div>
        <ul className="admin-news">
          {items.map((item) => (
            <li key={item.id} className={item.hidden ? "is-hidden" : ""}>
              <span>
                <a href={item.url} target="_blank" rel="noopener noreferrer nofollow">
                  {item.title}
                </a>
                <small className="muted">
                  {names.get(item.source) ?? item.source} · {formatDate(item.published_at)}
                  {item.hidden && " · masqué"}
                </small>
              </span>
              <RowAction
                kind={item.hidden ? "show-news" : "hide-news"}
                id={String(item.id)}
                label={item.hidden ? "Réafficher" : "Masquer"}
              />
            </li>
          ))}
          {items.length === 0 && <li className="muted">Aucun article.</li>}
        </ul>
      </section>
    </>
  );
}
