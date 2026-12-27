"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { setPublicProfileAction } from "@/app/actions";

/** Active ou désactive le profil public (portfolio) de l'élève connecté. */
export function PublicProfileToggle({ login, initial }: { login: string; initial: boolean }) {
  const router = useRouter();
  const [isPublic, setIsPublic] = useState(initial);
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);

  return (
    <div className="public-toggle">
      <label className="public-toggle-switch">
        <input
          type="checkbox"
          checked={isPublic}
          disabled={pending}
          onChange={(event) => {
            const next = event.target.checked;
            setIsPublic(next); // la case réagit tout de suite ; elle revient en arrière si le serveur refuse
            setError(null);
            startTransition(async () => {
              const result = await setPublicProfileAction(next);
              if (result.ok) {
                setIsPublic(result.data.public);
                router.refresh();
              } else {
                setIsPublic(!next);
                setError("Impossible pour le moment, réessaie.");
              }
            });
          }}
        />
        <span>Rendre mon profil public</span>
      </label>
      <p className="muted">
        {isPublic ? (
          <>
            Ta page est visible par tous :{" "}
            <Link href={`/u/${encodeURIComponent(login)}`}>/u/{login}</Link>. Elle ne montre que tes certificats, tes
            projets finaux réussis et tes badges, jamais tes notes de quiz ni ton activité.
          </>
        ) : (
          "Désactivé : personne d'autre que toi ne voit ta progression."
        )}
      </p>
      {error && (
        <span role="alert" className="form-error">
          {error}
        </span>
      )}
    </div>
  );
}
