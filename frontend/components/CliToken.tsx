"use client";

import { useState, useTransition } from "react";
import { createCliTokenAction } from "@/app/actions";
import { CodeBlock } from "./CodeBlock";

// Génère un jeton pour la CLI. Il n'est affiché qu'une fois : le serveur
// n'en garde que l'empreinte et ne peut pas le réafficher.
export function CliToken({ site }: { site: string }) {
  const [token, setToken] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();

  function generate() {
    setError(null);
    startTransition(async () => {
      const result = await createCliTokenAction();
      if (result.ok) setToken(result.data.token);
      else setError("Impossible de générer un jeton. Reconnecte-toi puis réessaie.");
    });
  }

  return (
    <div className="cli-token">
      <p>
        Sur ta VM de travail, installe la CLI <code>pipeline</code> (Python 3, aucune dépendance) :
      </p>
      <CodeBlock>
        <code>
          {`mkdir -p ~/.local/bin
curl -fsSL ${site}/api/cli/download -o ~/.local/bin/pipeline
chmod +x ~/.local/bin/pipeline`}
        </code>
      </CodeBlock>

      {token ? (
        <>
          <p>
            Puis connecte-la à ton compte. <strong>Copie ce jeton maintenant</strong> : il ne sera plus
            affiché.
          </p>
          <CodeBlock>
            <code>{`pipeline login ${token} --site ${site}`}</code>
          </CodeBlock>
        </>
      ) : (
        <button type="button" className="button" onClick={generate} disabled={pending}>
          {pending ? "Génération…" : "Générer un jeton pour la CLI"}
        </button>
      )}
      {error && <p className="error">{error}</p>}
      <p className="muted">
        Ensuite, dans chaque chapitre : <code>pipeline check docker-dca 13</code> valide toutes les
        étapes, <code>pipeline check docker-dca 13 2</code> seulement l&apos;étape 2.
      </p>
    </div>
  );
}
