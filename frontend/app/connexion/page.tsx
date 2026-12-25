import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { getAuthConfig, getMe } from "@/lib/api";
import { safeNext } from "@/lib/session";

export const metadata: Metadata = { title: "Se connecter" };

const ERRORS: Record<string, string> = {
  "github-indisponible": "La connexion GitHub n'est pas encore configurée sur ce serveur.",
  "github-refuse": "GitHub a refusé la connexion. Réessaie.",
  "session-expiree": "La demande de connexion a expiré. Réessaie.",
  "dev-indisponible": "La connexion de développement est désactivée.",
};

type Props = { searchParams: Promise<{ next?: string; erreur?: string }> };

export default async function LoginPage({ searchParams }: Props) {
  const { next, erreur } = await searchParams;
  const target = safeNext(next);
  if (await getMe()) redirect(target);
  const config = await getAuthConfig();

  return (
    <div className="container narrow auth-page">
      <div className="card auth-card">
        <h1>Se connecter</h1>
        <p className="muted">
          Ton compte garde ta progression et tes scores sur tous tes appareils, et te donne accès
          aux quiz.
        </p>

        {erreur && ERRORS[erreur] && <p className="error">{ERRORS[erreur]}</p>}

        {config.github ? (
          <a href={`/auth/github?next=${encodeURIComponent(target)}`} className="button github-button">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden>
              <path d="M12 .5a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1-.7.1-.7.1-.7 1.2 0 1.9 1.2 1.9 1.2 1 1.8 2.8 1.3 3.5 1 0-.8.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-6 0-1.2.5-2.3 1.3-3.1-.2-.4-.6-1.6 0-3.2 0 0 1-.3 3.4 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.7 1.6.2 2.8.1 3.2.8.8 1.3 1.9 1.3 3.1 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .5Z" />
            </svg>
            Continuer avec GitHub
          </a>
        ) : (
          <p className="callout">
            La connexion GitHub n&apos;est pas encore configurée. Voir <code>docs/connexion-github.md</code>.
          </p>
        )}

        {config.dev && (
          <form method="post" action="/auth/dev" className="dev-login">
            <p className="muted">
              <span className="badge badge-warn">Développement</span> Connexion sans GitHub, désactivée en
              production.
            </p>
            <input type="hidden" name="next" value={target} />
            <label>
              Pseudo
              <input name="login" placeholder="seydou" maxLength={100} required />
            </label>
            <button type="submit" className="button">
              Se connecter (dev)
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
