"use client";

import { isValidElement, useRef, useState } from "react";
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

/** Langage du bloc, lu sur l'élément <code class="language-xxx"> produit par le Markdown. */
function languageOf(children: React.ReactNode): string | null {
  if (!isValidElement<{ className?: string }>(children)) return null;
  const match = /language-([\w-]+)/.exec(children.props.className ?? "");
  return match ? match[1] : null;
}

// 90 % pratique = beaucoup de commandes à taper : un bouton « Copier » sur chaque bloc.
export function CodeBlock({ children }: { children: React.ReactNode }) {
  const ref = useRef<HTMLPreElement>(null);
  const [copied, setCopied] = useState(false);
  const language = languageOf(children);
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
