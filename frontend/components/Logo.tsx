import Link from "next/link";

/**
 * Icône Pipeline : un « P » dont sort une flèche verte, ce qui avance dans le pipeline.
 * Mêmes tracés que app/icon.svg (favicon) et lib/og.tsx (images de partage).
 */
export function LogoMark({ size = 30 }: { size?: number }) {
  return (
    <svg className="logo-mark" width={size} height={size} viewBox="0 0 32 32" aria-hidden focusable="false">
      <rect width="32" height="32" rx="8" fill="#1d1233" />
      <path d="M10 25V7h7a5.5 5.5 0 0 1 0 11h-7" fill="none" stroke="#fff" strokeWidth="3.6" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M17 21.5 23.5 25 17 28.5Z" fill="#34b585" />
    </svg>
  );
}

/** Logotype : PIPELINE en capitales, les deux « I » en dégradé, comme des tuyaux. */
export function Logo({ withMark = true }: { withMark?: boolean }) {
  return (
    <Link href="/" className="logo" aria-label="Pipeline, accueil">
      {withMark && <LogoMark />}
      <span className="logo-word" aria-hidden>
        P<span className="logo-pipe">I</span>PEL<span className="logo-pipe">I</span>NE
      </span>
    </Link>
  );
}
