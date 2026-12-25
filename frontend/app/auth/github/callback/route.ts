// 2e étape OAuth : GitHub nous renvoie un code. On vérifie le state, puis
// l'API échange le code contre le profil et nous rend un jeton de session.
import { NextResponse, type NextRequest } from "next/server";
import { loginWithGitHub } from "@/lib/api";
import { NEXT_COOKIE, STATE_COOKIE, publicUrl, safeNext, setSessionCookie } from "@/lib/session";

export async function GET(request: NextRequest) {
  const code = request.nextUrl.searchParams.get("code");
  const state = request.nextUrl.searchParams.get("state");
  const expected = request.cookies.get(STATE_COOKIE)?.value;

  if (!code || !state || !expected || state !== expected) {
    return NextResponse.redirect(publicUrl("/connexion?erreur=session-expiree"));
  }

  const result = await loginWithGitHub(code, publicUrl("/auth/github/callback"));
  if (!result.ok) {
    return NextResponse.redirect(publicUrl("/connexion?erreur=github-refuse"));
  }

  const response = NextResponse.redirect(publicUrl(safeNext(request.cookies.get(NEXT_COOKIE)?.value)));
  setSessionCookie(response, result.data.token);
  response.cookies.delete(STATE_COOKIE);
  response.cookies.delete(NEXT_COOKIE);
  return response;
}
