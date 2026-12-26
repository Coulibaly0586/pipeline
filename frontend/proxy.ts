import { NextResponse, type NextRequest } from "next/server";
import { siteUrl } from "@/lib/site";

/**
 * Content-Security-Policy stricte, avec un nonce neuf à chaque requête.
 *
 * Seuls les scripts portant ce nonce s'exécutent : Next.js l'ajoute à ses
 * propres scripts (il le lit dans l'en-tête de la requête), le layout l'ajoute
 * au script du thème. Un script injecté par une faille XSS n'a pas le nonce :
 * le navigateur refuse de l'exécuter. Toutes les pages sont rendues à la
 * demande (layout en force-dynamic), condition pour qu'un nonce existe.
 */
function contentSecurityPolicy(nonce: string, dev = process.env.NODE_ENV === "development") {
  return [
    "default-src 'self'",
    // 'strict-dynamic' : les scripts chargés par un script autorisé le sont aussi.
    // 'unsafe-eval' en développement seulement (piles d'erreurs de React).
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${dev ? " 'unsafe-eval'" : ""}`,
    // Attributs style="" rendus par React : sans danger pour l'exécution de code
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob: https://avatars.githubusercontent.com", // avatars GitHub
    "font-src 'self'", // polices auto-hébergées par next/font
    `connect-src 'self'${dev ? " ws:" : ""}`, // ws: : rechargement à chaud en développement
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
    ...(siteUrl().startsWith("https://") ? ["upgrade-insecure-requests"] : []),
  ].join("; ");
}

export function proxy(request: NextRequest) {
  const nonce = btoa(crypto.randomUUID());
  const policy = contentSecurityPolicy(nonce);

  const headers = new Headers(request.headers);
  headers.set("x-nonce", nonce);
  headers.set("Content-Security-Policy", policy);
  const response = NextResponse.next({ request: { headers } });
  response.headers.set("Content-Security-Policy", policy);
  return response;
}

export const config = {
  matcher: [
    {
      // Pas les routes d'API ni les fichiers statiques : la politique ne sert qu'aux pages HTML
      source: "/((?!api/|_next/static|_next/image|favicon.ico).*)",
      missing: [
        { type: "header", key: "next-router-prefetch" },
        { type: "header", key: "purpose", value: "prefetch" },
      ],
    },
  ],
};
