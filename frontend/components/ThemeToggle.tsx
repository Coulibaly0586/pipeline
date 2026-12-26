"use client";

import { useState } from "react";
import { useBrowserValue } from "@/lib/useBrowserValue";
import { Icon, type IconName } from "./Icon";

type Theme = "light" | "dark";

export const THEME_KEY = "pipeline:theme";
const NEXT: Record<Theme, Theme> = { dark: "light", light: "dark" };
const META: Record<Theme, { icon: IconName; label: string }> = {
  dark: { icon: "moon", label: "Thème : sombre" },
  light: { icon: "sun", label: "Thème : clair" },
};

/**
 * Script exécuté AVANT l'affichage (dans le <head>) : applique le thème
 * choisi sans « flash » de la mauvaise couleur au chargement.
 * Sombre par défaut ; seul le choix « clair » est retenu.
 */
export const themeInitScript = `try{if(localStorage.getItem("${THEME_KEY}")==="light")document.documentElement.dataset.theme="light"}catch(e){}`;

function apply(theme: Theme) {
  document.documentElement.dataset.theme = theme;
  try {
    if (theme === "light") localStorage.setItem(THEME_KEY, theme);
    else localStorage.removeItem(THEME_KEY);
  } catch {
    // stockage indisponible : le choix vaut pour cette page seulement
  }
}

function readTheme(): Theme {
  return document.documentElement.dataset.theme === "light" ? "light" : "dark";
}

export function ThemeToggle() {
  // Le thème posé par themeInitScript avant l'affichage, tant qu'on n'a pas cliqué
  const initial = useBrowserValue(readTheme, "dark");
  const [chosen, setTheme] = useState<Theme | null>(null);
  const theme = chosen ?? initial;

  const { icon, label } = META[theme];
  return (
    <button
      type="button"
      className="icon-button"
      onClick={() => {
        const next = NEXT[theme];
        apply(next);
        setTheme(next);
      }}
      aria-label={`${label}. Cliquer pour changer.`}
      title={label}
    >
      <Icon name={icon} size={18} />
    </button>
  );
}
