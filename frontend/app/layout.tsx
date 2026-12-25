import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import { MobileMenu } from "@/components/MobileMenu";
import { ProgressSync } from "@/components/progress/ProgressSync";
import { ThemeToggle, themeInitScript } from "@/components/ThemeToggle";
import { getMe, getProgress } from "@/lib/api";
import type { ProgressStore } from "@/lib/progress";
import "./globals.css";

// Les pages lisent l'API à chaque requête (pas de pré-rendu au build,
// l'API n'existe pas pendant `docker build`).
export const dynamic = "force-dynamic";

// Polices auto-hébergées par Next.js : pas de requête vers Google côté élève
const sans = Geist({ subsets: ["latin"], variable: "--font-sans", display: "swap" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap" });

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f7f7f4" },
    { media: "(prefers-color-scheme: dark)", color: "#111214" },
  ],
};

export const metadata: Metadata = {
  title: { default: "Pipeline", template: "%s · Pipeline" },
  description: "Apprends le DevOps en pratiquant : 10 % théorie, 90 % pratique, un score à la fin.",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const me = await getMe();
  let server: ProgressStore | null = null;
  if (me) {
    server = {};
    for (const p of await getProgress()) {
      server[`${p.course_id}/${p.chapter_id}`] = {
        steps: p.steps,
        verified: p.verified,
        bestQuiz: p.best_quiz,
        attempts24h: p.attempts_24h,
      };
    }
  }

  return (
    // suppressHydrationWarning : data-theme est posé par le script avant React
    <html lang="fr" className={`${sans.variable} ${mono.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body>
        <a href="#contenu" className="skip-link">
          Aller au contenu
        </a>
        <ProgressSync server={server} />
        <header className="site-header">
          <div className="header-inner">
            <Link href="/" className="logo">
              <span className="logo-mark" aria-hidden>
                ▸
              </span>
              pipeline
            </Link>
            <nav className="main-nav">
              <Link href="/#cours">Cours</Link>
              <Link href="/#methode">La méthode</Link>
            </nav>
            <ThemeToggle />
            {me ? (
              <Link href="/profil" className="user-chip desktop-only">
                {me.user.avatar_url ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={me.user.avatar_url} alt="" width={28} height={28} />
                ) : (
                  <span className="avatar-fallback" aria-hidden>
                    {me.user.login.slice(0, 1).toUpperCase()}
                  </span>
                )}
                <span className="user-login">{me.user.login}</span>
              </Link>
            ) : (
              <Link href="/connexion" className="header-login desktop-only">
                Se connecter
              </Link>
            )}
            <Link href="/commencer" className="pill header-cta desktop-only">
              Commencer
            </Link>
            <MobileMenu user={me ? { login: me.user.login } : null} />
          </div>
        </header>

        <main id="contenu" tabIndex={-1}>
          {children}
        </main>

        <footer className="site-footer">
          <div className="footer-inner">
            <div className="footer-brand">
              <span className="logo">
                <span className="logo-mark" aria-hidden>
                  ▸
                </span>
                pipeline
              </span>
              <p className="muted">
                Des cours DevOps en français, 10 % théorie, 90 % pratique, sur des projets réels.
              </p>
            </div>
            <div>
              <h4>Cours</h4>
              <Link href="/cours/docker-dca">Docker - DCA</Link>
              <Link href="/cours/linux-essentiels">Linux</Link>
              <Link href="/cours/kubernetes-cka">Kubernetes - CKA</Link>
              <Link href="/cours/terraform-iac">Terraform</Link>
            </div>
            <div>
              <h4>Plateforme</h4>
              <Link href="/#methode">La méthode</Link>
              <Link href="/#niveaux">Les niveaux</Link>
              <Link href={me ? "/profil" : "/connexion"}>{me ? "Mon profil" : "Se connecter"}</Link>
            </div>
          </div>
          <p className="footer-bottom muted">© {new Date().getFullYear()} Pipeline</p>
        </footer>
      </body>
    </html>
  );
}
