"use client";

import { useRef, useState } from "react";

// 90 % pratique = beaucoup de commandes à taper : un bouton « Copier » partout.
export function CodeBlock({ children }: { children: React.ReactNode }) {
  const ref = useRef<HTMLPreElement>(null);
  const [copied, setCopied] = useState(false);

  async function copy() {
    const text = ref.current?.innerText ?? "";
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Presse-papiers refusé (HTTP non sécurisé, permissions) : rien à faire.
    }
  }

  return (
    <div className="code-block">
      <button type="button" onClick={copy} className="copy-button">
        {copied ? "Copié ✓" : "Copier"}
      </button>
      <pre ref={ref}>{children}</pre>
    </div>
  );
}
