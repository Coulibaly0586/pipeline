import type { Metadata, Viewport } from "next";
import { Archivo, Geist, Geist_Mono } from "next/font/google";
import { headers } from "next/headers";
import Link from "next/link";
import { Logo } from "@/components/Logo";
import { MobileMenu } from "@/components/MobileMenu";
import { ProgressSync } from "@/components/progress/ProgressSync";
import { SearchDialog } from "@/components/SearchDialog";
import { SiteFooter } from "@/components/SiteFooter";
import { ThemeToggle, themeInitScript } from "@/components/ThemeToggle";
import { getMe, getProgressStore, getRevisionSummary } from "@/lib/api";
import type { ProgressStore } from "@/lib/progress";
import { OG_BASE, siteUrl } from "@/lib/site";
import "./globals.css";
import "./refonte.css";

// Les pages lisent l'API à chaque requête (pas de pré-rendu au build,
// l'API n'existe pas pendant `docker build`).
export const dynamic = "force-dynamic";

// Polices auto-hébergées par Next.js : pas de requête vers Google côté élève
const sans = Geist({ subsets: ["latin"], variable: "--font-sans", display: "swap" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap" });
// Titres : une grotesque très grasse
const display = Archivo({ subsets: ["latin"], weight: ["700", "800", "900"], variable: "--font-display", display: "swap" });

export const viewport: Viewport = {
  themeColor: "#1b1f27",
};

const description = "Apprends le DevOps en pratiquant : 10 % théorie, 90 % pratique, un score à la fin.";

// generateMetadata : PUBLIC_URL est lu au démarrage du serveur (image Docker unique pour tous les domaines)
export async function generateMetadata(): Promise<Metadata> {
  return {
    metadataBase: new URL(siteUrl()),
    title: { default: "Pipeline", template: "%s · Pipeline" },
    description,
    applicationName: "Pipeline",
    openGraph: { ...OG_BASE, type: "website", title: "Pipeline", description },
    twitter: { card: "summary_large_image" },
  };
}

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const nonce = (await headers()).get("x-nonce") ?? undefined; // posé par proxy.ts (CSP)
  const me = await getMe();
  const [server, revision]: [ProgressStore | null, Awaited<ReturnType<typeof getRevisionSummary>>] = me
    ? await Promise.all([getProgressStore(), getRevisionSummary().catch(() => null)])
    : [null, null];
  const due = revision?.due ?? 0; // questions à revoir aujourd'hui (révision espacée)

  return (
    // suppressHydrationWarning : data-theme est posé par le script avant React
    <html lang="fr" className={`${sans.variable} ${mono.variable} ${display.variable}`} suppressHydrationWarning>
      <head>
        <script nonce={nonce} dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body>
        <a href="#contenu" className="skip-link">
          Aller au contenu
        </a>
        <ProgressSync server={server} />
        <header className="site-header">
          <div className="header-inner">
            <Logo />
            <nav className="main-nav">
              <Link href="/cours">Cours</Link>
              <Link href="/missions">Mises en situation</Link>
              <Link href="/veille">Veille</Link>
              <Link href="/blog">Blog</Link>
              <Link href="/#methode">La méthode</Link>
              <Link href="/a-propos">À propos</Link>
              {me && (
                <Link href="/revision">
                  Révision
                  {due > 0 && (
                    <span className="nav-count" aria-label={`${due} à revoir aujourd'hui`}>
                      {due}
                    </span>
                  )}
                </Link>
              )}
            </nav>
            <div className="header-actions">
              <SearchDialog />
              <ThemeToggle />
              <span className="header-sep desktop-only" aria-hidden />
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
              <MobileMenu user={me ? { login: me.user.login, due } : null} />
            </div>
          </div>
        </header>

        <main id="contenu" tabIndex={-1}>
          {children}
        </main>

        <SiteFooter loggedIn={me !== null} />
      </body>
    </html>
  );
}
