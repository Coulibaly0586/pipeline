import type { Metadata } from "next";
import Link from "next/link";
import { Icon } from "@/components/Icon";
import { getGlossary } from "@/lib/api";

export const metadata: Metadata = {
  title: "Glossaire",
  description: "Les termes du DevOps expliqués simplement, avec le chapitre où chaque notion est détaillée.",
};

const letterOf = (term: string) =>
  term.normalize("NFKD").charAt(0).toUpperCase();

export default async function GlossaryPage() {
  const terms = await getGlossary();
  const letters = [...new Set(terms.map((t) => letterOf(t.term)))];

  return (
    <div className="container narrow">
      <header className="about-hero page-head tint-warm">
        <span className="page-icon" aria-hidden>
          <Icon name="book" size={26} />
        </span>
        <span className="tag">Glossaire</span>
        <h1>Les mots du DevOps, simplement.</h1>
        <p className="lead">
          {terms.length} termes. Dans les chapitres, la première apparition de chacun est soulignée :
          survole-la (ou sélectionne-la au clavier) pour voir sa définition.
        </p>
      </header>

      <nav className="glossary-letters" aria-label="Lettres">
        {letters.map((letter) => (
          <a key={letter} href={`#lettre-${letter}`}>
            {letter}
          </a>
        ))}
      </nav>

      {letters.map((letter) => (
        <section key={letter} id={`lettre-${letter}`} className="glossary-group anchor">
          <h2>{letter}</h2>
          <dl>
            {terms
              .filter((t) => letterOf(t.term) === letter)
              .map((term) => {
                const [courseId, chapterId] = term.see?.split("/") ?? [];
                return (
                  <div key={term.id} id={term.id} className="glossary-entry anchor">
                    <dt>
                      {term.term}
                      {term.aliases.length > 0 && <span className="muted"> · {term.aliases.join(", ")}</span>}
                    </dt>
                    <dd>
                      {term.definition}
                      {term.see && (
                        <Link href={`/cours/${courseId}/${chapterId}`} className="glossary-see">
                          Voir le chapitre →
                        </Link>
                      )}
                    </dd>
                  </div>
                );
              })}
          </dl>
        </section>
      ))}
    </div>
  );
}
