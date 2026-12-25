// Connexion de développement (sans GitHub). L'API refuse si AUTH_DEV_LOGIN n'est pas activé.
import { NextResponse, type NextRequest } from "next/server";
import { loginDev } from "@/lib/api";
import { publicUrl, safeNext, setSessionCookie } from "@/lib/session";

export async function POST(request: NextRequest) {
  const form = await request.formData();
  const login = String(form.get("login") ?? "").trim();
  const result = await loginDev(login || "dev");
  if (!result.ok) {
    return NextResponse.redirect(publicUrl("/connexion?erreur=dev-indisponible"), 303);
  }
  const response = NextResponse.redirect(publicUrl(safeNext(String(form.get("next") ?? ""))), 303);
  setSessionCookie(response, result.data.token);
  return response;
}
