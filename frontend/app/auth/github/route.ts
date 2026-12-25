// 1re étape OAuth : on envoie l'élève chez GitHub avec un « state » aléatoire,
// gardé dans un cookie pour vérifier au retour que c'est bien nous qui l'avons envoyé.
import { NextResponse, type NextRequest } from "next/server";
import { getGitHubAuthorizeUrl } from "@/lib/api";
import { NEXT_COOKIE, STATE_COOKIE, publicUrl, safeNext, setShortCookie } from "@/lib/session";

export async function GET(request: NextRequest) {
  const state = crypto.randomUUID();
  const authorize = await getGitHubAuthorizeUrl(state, publicUrl("/auth/github/callback"));
  if (!authorize) {
    return NextResponse.redirect(publicUrl("/connexion?erreur=github-indisponible"));
  }
  const response = NextResponse.redirect(authorize.url);
  setShortCookie(response, STATE_COOKIE, state);
  setShortCookie(response, NEXT_COOKIE, safeNext(request.nextUrl.searchParams.get("next")));
  return response;
}
