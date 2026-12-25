import { NextResponse, type NextRequest } from "next/server";
import { SESSION_COOKIE, logout } from "@/lib/api";
import { publicUrl } from "@/lib/session";

// POST uniquement : un simple lien (GET) ne doit pas pouvoir déconnecter quelqu'un.
export async function POST(request: NextRequest) {
  const token = request.cookies.get(SESSION_COOKIE)?.value;
  if (token) await logout(token); // supprime aussi la session côté serveur
  const response = NextResponse.redirect(publicUrl("/"), 303);
  response.cookies.delete(SESSION_COOKIE);
  return response;
}
