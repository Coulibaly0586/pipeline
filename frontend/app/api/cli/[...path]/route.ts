// Relais de la CLI `pipeline` vers l'API : seul le site est exposé sur Internet,
// l'API FastAPI reste sur le réseau interne de Docker.
import type { NextRequest } from "next/server";

type Context = { params: Promise<{ path: string[] }> };

const FORWARDED_HEADERS = ["authorization", "content-type", "accept", "user-agent"];

async function forward(request: NextRequest, { params }: Context): Promise<Response> {
  const { path } = await params;
  const url = `${process.env.API_URL ?? "http://localhost:8000"}/api/cli/${path.map(encodeURIComponent).join("/")}`;

  const headers = new Headers();
  for (const name of FORWARDED_HEADERS) {
    const value = request.headers.get(name);
    if (value) headers.set(name, value);
  }

  try {
    const response = await fetch(url, {
      method: request.method,
      headers,
      body: request.method === "GET" ? undefined : await request.text(),
      cache: "no-store",
    });
    return new Response(response.body, {
      status: response.status,
      headers: { "content-type": response.headers.get("content-type") ?? "application/json" },
    });
  } catch {
    return Response.json({ detail: "API indisponible" }, { status: 503 });
  }
}

export const GET = forward;
export const POST = forward;
