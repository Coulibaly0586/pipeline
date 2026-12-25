import Link from "next/link";
import { getCourses, getPlatformStatus } from "@/lib/api";
import { REPO_URL } from "@/lib/site";
import { Icon } from "./Icon";
import { byPath } from "@/lib/path";

/** Version déployée : le tag d'image (sha-xxxxxxx) injecté au build par la CI. */
const VERSION = process.env.APP_VERSION ?? "dev";

export async function SiteFooter({ loggedIn }: { loggedIn: boolean }) {
  const [courses, status] = await Promise.all([getCourses().catch(() => []), getPlatformStatus()]);
  const commit = VERSION.startsWith("sha-") ? VERSION.slice(4) : null;

  return (
    <footer className="site-footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <Link href="/" className="logo">
            <span className="logo-mark" aria-hidden>
              ▸
            </span>
            pipeline
          </Link>
          <p className="muted">
            Des cours DevOps en français : 10 % de théorie, 90 % de pratique sur un vrai projet, et des
            vérifications automatiques à chaque étape.
          </p>
          <a href={REPO_URL} className="footer-github" target="_blank" rel="noreferrer">
            <Icon name="github" size={16} /> Code source sur GitHub
          </a>
        </div>

        <nav aria-label="Cours">
          <h4>Apprendre</h4>
          {byPath(courses).map((course) => (
            <Link key={course.id} href={`/cours/${course.id}`}>
              {course.title.split(" - ")[0]}
              {course.status === "soon" && <span className="footer-soon">bientôt</span>}
            </Link>
          ))}
          <Link href="/glossaire">Glossaire</Link>
        </nav>

        <nav aria-label="Plateforme">
          <h4>Plateforme</h4>
          <Link href="/#methode">La méthode</Link>
          <Link href="/informations">Informations</Link>
          <Link href="/a-propos">À propos</Link>
          <Link href="/a-propos#feuille-de-route">Feuille de route</Link>
          <Link href={loggedIn ? "/profil" : "/connexion"}>{loggedIn ? "Mon profil" : "Se connecter"}</Link>
        </nav>

        <nav aria-label="Contribuer">
          <h4>Contribuer</h4>
          <a href={`${REPO_URL}/issues/new`} target="_blank" rel="noreferrer">
            Signaler une erreur
          </a>
          <a href={`${REPO_URL}/tree/main/courses`} target="_blank" rel="noreferrer">
            Proposer un chapitre
          </a>
          <a href={`${REPO_URL}/blob/main/docs/format-cours.md`} target="_blank" rel="noreferrer">
            Format des cours
          </a>
        </nav>
      </div>

      <div className="footer-bottom">
        <span>© {new Date().getFullYear()} Pipeline · construit avec Docker, FastAPI et Next.js</span>
        <span className="footer-status">
          <span className={`status-dot ${status === "ok" ? "is-ok" : "is-ko"}`} aria-hidden />
          {status === "ok" ? "Tous les services fonctionnent" : "Service perturbé"}
          <span className="footer-version">
            {commit ? (
              <a href={`${REPO_URL}/commit/${commit}`} target="_blank" rel="noreferrer">
                {VERSION}
              </a>
            ) : (
              VERSION
            )}
          </span>
        </span>
      </div>
    </footer>
  );
}
