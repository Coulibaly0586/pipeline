import "server-only";
import type { NextResponse } from "next/server";
import { SESSION_COOKIE } from "./api";

export const STATE_COOKIE = "pipeline_oauth_state";
export const NEXT_COOKIE = "pipeline_after_login";

/** URL publique du site (callback OAuth). */
export function publicUrl(path = ""): string {
  return `${process.env.PUBLIC_URL ?? "http://localhost:3000"}${path}`;
}

const secure = process.env.COOKIE_SECURE === "true"; // true en production (HTTPS)

export function setSessionCookie(response: NextResponse, token: string) {
  response.cookies.set(SESSION_COOKIE, token, {
    httpOnly: true, // inaccessible au JavaScript : protège contre le vol par XSS
    sameSite: "lax", // non envoyé par les requêtes POST d'autres sites (CSRF)
    secure,
    path: "/",
    maxAge: 60 * 60 * 24 * 30,
  });
}

export function setShortCookie(response: NextResponse, name: string, value: string) {
  response.cookies.set(name, value, { httpOnly: true, sameSite: "lax", secure, path: "/", maxAge: 600 });
}

/** N'accepte qu'un chemin interne (évite les redirections ouvertes vers un autre site). */
export function safeNext(value: string | null | undefined): string {
  return value && value.startsWith("/") && !value.startsWith("//") ? value : "/profil";
}
