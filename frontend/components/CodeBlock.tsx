"use client";

import { useRef, useState } from "react";
import { Icon } from "./Icon";

const LABELS: Record<string, string> = {
  bash: "Terminal",
  sh: "Terminal",
  shell: "Terminal",
  dockerfile: "Dockerfile",
  yaml: "YAML",
  yml: "YAML",
  js: "JavaScript",
  javascript: "JavaScript",
  ts: "TypeScript",
  json: "JSON",
  python: "Python",
  sql: "SQL",
  ini: "Config",
};

// 90 % pratique = beaucoup de commandes à taper : un bouton « Copier » sur chaque bloc.
// Le langage arrive en texte, déterminé côté serveur (Markdown) : le lire ici sur les enfants
// donnait un résultat différent au rendu serveur et dans le navigateur (erreur d'hydratation,
// qui reconstruisait toute la page et lui faisait perdre le thème clair).
export function CodeBlock({ children, language = null }: { children: React.ReactNode; language?: string | null }) {
  const ref = useRef<HTMLPreElement>(null);
  const [copied, setCopied] = useState(false);
  const label = language ? (LABELS[language] ?? language) : null;

  async function copy() {
    try {
      await navigator.clipboard.writeText(ref.current?.innerText ?? "");
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Presse-papiers refusé (HTTP non sécurisé, permissions) : rien à faire.
    }
  }

  return (
    <figure className={`code-block ${label ? "" : "is-plain"}`}>
      <figcaption className="code-head">
        {label && (
          <span className="code-lang">
            {label === "Terminal" && <Icon name="terminal" size={14} />}
            {label}
          </span>
        )}
        <button type="button" onClick={copy} className="copy-button" aria-label="Copier le code">
          <Icon name={copied ? "check" : "copy"} size={14} />
          <span aria-live="polite">{copied ? "Copié" : "Copier"}</span>
        </button>
      </figcaption>
      {/* tabIndex : un bloc qui défile horizontalement doit être atteignable au clavier */}
      <pre ref={ref} tabIndex={0}>
        {children}
      </pre>
    </figure>
  );
}
