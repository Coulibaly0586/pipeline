"use client";

import { Children, useId, useState } from "react";

/** Plusieurs variantes d'un même bloc de code (ex. Ubuntu / macOS / WSL). */
export function CodeTabs({ labels, children }: { labels: string[]; children: React.ReactNode }) {
  const panels = Children.toArray(children).filter((child) => typeof child !== "string");
  const [active, setActive] = useState(0);
  const id = useId();

  function onKeyDown(event: React.KeyboardEvent) {
    // Flèches gauche / droite entre les onglets (motif ARIA « tabs »)
    if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
    const next = (active + (event.key === "ArrowRight" ? 1 : -1) + panels.length) % panels.length;
    setActive(next);
    document.getElementById(`${id}-tab-${next}`)?.focus();
  }

  return (
    <div className="code-tabs">
      <div role="tablist" className="code-tabs-list" onKeyDown={onKeyDown}>
        {labels.map((label, index) => (
          <button
            key={label}
            id={`${id}-tab-${index}`}
            type="button"
            role="tab"
            aria-selected={index === active}
            aria-controls={`${id}-panel-${index}`}
            tabIndex={index === active ? 0 : -1}
            onClick={() => setActive(index)}
          >
            {label}
          </button>
        ))}
      </div>
      {panels.map((panel, index) => (
        <div
          key={index}
          id={`${id}-panel-${index}`}
          role="tabpanel"
          aria-labelledby={`${id}-tab-${index}`}
          hidden={index !== active}
        >
          {panel}
        </div>
      ))}
    </div>
  );
}
