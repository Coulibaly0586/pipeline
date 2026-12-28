import { ImageResponse } from "next/og";

// Image de partage (LinkedIn, Slack, X…) : 1200 × 630, aux couleurs du site
export const ogSize = { width: 1200, height: 630 };

const TONES: Record<string, string> = {
  container: "#4fd1b6",
  terminal: "#f0b257",
  cluster: "#93a3f5",
  infra: "#c79bef",
  shield: "#f2878c",
  flow: "#7cc7ea",
  branch: "#a8c070",
  gear: "#d98cb4",
  chart: "#e0b45c",
  sync: "#6cc4c8",
  lock: "#e08a9a",
  key: "#e8cf6a",
  network: "#6fb0e8",
  fox: "#f0915a",
  pager: "#ec8a7f",
};

type Card = { eyebrow: string; title: string; subtitle?: string; tone?: string; footer?: string };

/** Mêmes couleurs que le site (thème sombre) et même icône que components/Logo.tsx. */
export function ogCard({ eyebrow, title, subtitle, tone = "container", footer }: Card) {
  const color = TONES[tone] ?? TONES.container;
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          padding: "64px 72px",
          backgroundColor: "#1b1f27",
          backgroundImage: "radial-gradient(circle at 50% 0%, #4a2a8a 0%, #1b1f27 60%)",
          color: "#f3f4f7",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 40, fontWeight: 700, letterSpacing: 2 }}>
          <svg width="56" height="56" viewBox="0 0 32 32">
            <rect width="32" height="32" rx="8" fill="#1d1233" />
            <path d="M10 25V7h7a5.5 5.5 0 0 1 0 11h-7" fill="none" stroke="#fff" strokeWidth="3.6" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M17 21.5 23.5 25 17 28.5Z" fill="#34b585" />
          </svg>
          PIPELINE
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          <div style={{ fontSize: 28, color, textTransform: "uppercase", letterSpacing: 2 }}>{eyebrow}</div>
          <div style={{ fontSize: title.length > 40 ? 60 : 72, lineHeight: 1.1 }}>{title}</div>
          {subtitle && <div style={{ fontSize: 30, color: "#a4abb8", lineHeight: 1.35 }}>{subtitle}</div>}
        </div>
        <div style={{ display: "flex", fontSize: 26, color: "#34b585" }}>
          {footer ?? "Apprends le DevOps en pratiquant · 10 % théorie, 90 % pratique"}
        </div>
      </div>
    ),
    ogSize,
  );
}

/** Coupe un texte trop long pour l'image, sans couper un mot. */
export function clip(text: string, max = 140): string {
  if (text.length <= max) return text;
  const space = text.lastIndexOf(" ", max);
  return `${text.slice(0, space > 0 ? space : max).replace(/[,;:.]$/, "")}…`;
}
