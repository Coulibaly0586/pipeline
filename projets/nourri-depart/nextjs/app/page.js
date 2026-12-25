// Rendu côté serveur (SSR) à chaque requête : Next.js interroge Strapi
// via le DNS interne Docker (http://strapi:1337).
export const dynamic = "force-dynamic";

const STRAPI_URL = process.env.STRAPI_URL || "http://strapi:1337";

async function getRecettes() {
  try {
    const res = await fetch(`${STRAPI_URL}/api/recettes?sort=titre`, {
      cache: "no-store",
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const json = await res.json();
    return { recettes: json.data ?? [], error: null };
  } catch (e) {
    return { recettes: [], error: e.message };
  }
}

export default async function Home() {
  const { recettes, error } = await getRecettes();

  return (
    <>
      <header>
        <h1>🥕 Nourri</h1>
        <p>Recettes simples et de saison</p>
      </header>
      <main>
        {error && (
          <div className="alert">
            Strapi injoignable sur <code>{STRAPI_URL}</code> ({error}).
            <br />
            Le frontend fonctionne : démarrez Strapi puis rechargez la page.
          </div>
        )}
        {!error && recettes.length === 0 && (
          <div className="alert">
            Aucune recette publiée. Créez-en dans l&apos;admin Strapi
            (et donnez la permission <code>find</code> au rôle Public).
          </div>
        )}
        <div className="grid">
          {recettes.map((r) => (
            <article className="card" key={r.documentId}>
              <h2>{r.titre}</h2>
              <p className="meta">
                ⏱ {r.duree_minutes ?? "?"} min · {r.difficulte ?? "facile"}
              </p>
              <p>{r.description}</p>
            </article>
          ))}
        </div>
      </main>
      <footer>Stack Nourri : Traefik · Next.js · Strapi V5 · PostgreSQL</footer>
    </>
  );
}
