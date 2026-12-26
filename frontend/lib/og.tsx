import { ImageResponse } from "next/og";

// Image de partage (LinkedIn, Slack, X…) : 1200 × 630, aux couleurs du site
export const ogSize = { width: 1200, height: 630 };

const TONES: Record<string, string> = {
  container: "#0f7b6c",
  terminal: "#a15c07",
  cluster: "#3d4fb8",
  infra: "#7a3fa8",
  shield: "#b4232c",
  flow: "#0b6e99",
};

type Card = { eyebrow: string; title: string; subtitle?: string; tone?: string; footer?: string };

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
          background: "#f7f7f4",
          borderTop: `18px solid ${color}`,
          color: "#1c1d1f",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 14, fontSize: 34 }}>
          {/* Le ▸ du logo, dessiné : la police embarquée par next/og n'a pas ce glyphe */}
          <svg width="22" height="26" viewBox="0 0 22 26">
            <polygon points="0,0 22,13 0,26" fill="#0f7b6c" />
          </svg>
          pipeline
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          <div style={{ fontSize: 28, color, textTransform: "uppercase", letterSpacing: 2 }}>
            {eyebrow}
          </div>
          <div style={{ fontSize: title.length > 40 ? 60 : 72, lineHeight: 1.1 }}>{title}</div>
          {subtitle && <div style={{ fontSize: 30, color: "#5e6167", lineHeight: 1.35 }}>{subtitle}</div>}
        </div>
        <div style={{ display: "flex", fontSize: 26, color: "#5e6167" }}>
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
