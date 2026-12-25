"use client";

import { useEffect, useState } from "react";
import { Icon } from "./Icon";

const KEY = "pipeline:focus";

/**
 * Mode focus : masque l'en-tête, le sommaire et le pied de page pour pratiquer
 * sans distraction. Échap pour en sortir. Retenu d'un chapitre à l'autre.
 */
export function FocusMode() {
  const [on, setOn] = useState(false);

  // Au chargement : reprendre le choix précédent
  useEffect(() => {
    let saved = false;
    try {
      saved = window.localStorage.getItem(KEY) === "on";
    } catch {
      // stockage bloqué : le mode focus reste désactivé
    }
    if (saved) setOn(true); // eslint-disable-line react-hooks/set-state-in-effect -- valeur propre au navigateur
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    if (on) root.dataset.focus = "on";
    else delete root.dataset.focus;
    try {
      if (on) window.localStorage.setItem(KEY, "on");
      else window.localStorage.removeItem(KEY);
    } catch {
      // sans stockage, le choix vaut pour cette page seulement
    }
    if (!on) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !document.querySelector("dialog[open]")) setOn(false);
    };
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      delete root.dataset.focus; // en quittant la page de chapitre
    };
  }, [on]);

  return (
    <button
      type="button"
      className={`focus-toggle${on ? " is-on" : ""}`}
      aria-pressed={on}
      onClick={() => setOn((value) => !value)}
      title={on ? "Quitter le mode focus (Échap)" : "Masquer l'en-tête et le sommaire"}
    >
      <Icon name={on ? "close" : "book"} size={16} />
      {on ? "Quitter le mode focus" : "Mode focus"}
    </button>
  );
}
