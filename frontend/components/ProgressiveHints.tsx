"use client";

import { useEffect, useRef, useState } from "react";
import { recordHintAction } from "@/app/actions";
import { Icon } from "./Icon";

const KEY = "pipeline:indices:v1";

function readLevels(): Record<string, number> {
  try {
    const value = JSON.parse(window.localStorage.getItem(KEY) ?? "{}") as unknown;
    return value && typeof value === "object" ? (value as Record<string, number>) : {};
  } catch {
    return {};
  }
}

type Props = { courseId: string; chapterId: string; stepId: string; hints: React.ReactNode[] };

/**
 * Les indices se révèlent un par un : chercher d'abord, puis un coup de pouce,
 * puis un autre si besoin. Les indices vus restent affichés (gardés dans le
 * navigateur) ; pour un compte connecté, chaque révélation est aussi mesurée.
 */
export function ProgressiveHints({ courseId, chapterId, stepId, hints }: Props) {
  const key = `${courseId}/${chapterId}/${stepId}`;
  const [shown, setShown] = useState(0);
  const lastHint = useRef<HTMLDivElement>(null);
  const revealedNow = useRef(false);

  // Reprendre là où l'élève en était (valeur propre au navigateur)
  useEffect(() => {
    const saved = Math.min(readLevels()[key] ?? 0, hints.length);
    if (saved > 0) setShown(saved); // eslint-disable-line react-hooks/set-state-in-effect -- valeur du navigateur
  }, [key, hints.length]);

  // Le focus va sur l'indice qui vient d'apparaître (lecteurs d'écran, clavier)
  useEffect(() => {
    if (revealedNow.current) lastHint.current?.focus();
  }, [shown]);

  const reveal = () => {
    const next = Math.min(shown + 1, hints.length);
    revealedNow.current = true;
    setShown(next);
    try {
      window.localStorage.setItem(KEY, JSON.stringify({ ...readLevels(), [key]: next }));
    } catch {
      // stockage indisponible : l'indice reste visible le temps de la page
    }
    void recordHintAction(courseId, chapterId, stepId, next); // sans compte : simplement ignoré
  };

  return (
    <div className="hints">
      {hints.slice(0, shown).map((hint, i) => (
        <div
          key={i}
          className="hint"
          ref={i === shown - 1 ? lastHint : undefined}
          tabIndex={-1}
          aria-label={`Indice ${i + 1} sur ${hints.length}`}
        >
          <span className="hint-label">
            Indice {i + 1}/{hints.length}
          </span>
          {hint}
        </div>
      ))}
      {shown < hints.length && (
        <button type="button" className="hint-button" onClick={reveal}>
          <Icon name="book" size={15} />
          {shown === 0 ? `Bloqué ? Voir l'indice 1 sur ${hints.length}` : `Indice suivant (${shown + 1}/${hints.length})`}
        </button>
      )}
      {shown === 0 && hints.length > 1 && (
        <p className="hint-advice">Chaque indice en dit un peu plus : essaie d&apos;abord avec un seul.</p>
      )}
    </div>
  );
}
