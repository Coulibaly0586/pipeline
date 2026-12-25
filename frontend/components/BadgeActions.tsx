"use client";

import { Icon } from "./Icon";

/** Télécharger le badge (SVG) ou partager le cours sur LinkedIn. */
export function BadgeActions({ svgId, fileName, shareUrl }: { svgId: string; fileName: string; shareUrl: string }) {
  function download() {
    const svg = document.getElementById(svgId);
    if (!svg) return;
    const blob = new Blob([`<?xml version="1.0" encoding="UTF-8"?>\n${svg.outerHTML}`], { type: "image/svg+xml" });
    const url = URL.createObjectURL(blob);
    const link = Object.assign(document.createElement("a"), { href: url, download: fileName });
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <span className="badge-actions">
      <button type="button" onClick={download}>
        <Icon name="download" size={14} /> Télécharger
      </button>
      <a
        href={`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(shareUrl)}`}
        target="_blank"
        rel="noreferrer"
      >
        <Icon name="share" size={14} /> LinkedIn
      </a>
    </span>
  );
}
