"use client";

import { useEffect, useState } from "react";
import { Icon, type IconName } from "./Icon";

type Theme = "system" | "light" | "dark";

export const THEME_KEY = "pipeline:theme";
const NEXT: Record<Theme, Theme> = { system: "light", light: "dark", dark: "system" };
const META: Record<Theme, { icon: IconName; label: string }> = {
  system: { icon: "monitor", label: "Thème : automatique" },
  light: { icon: "sun", label: "Thème : clair" },
  dark: { icon: "moon", label: "Thème : sombre" },
};

/**
 * Script exécuté AVANT l'affichage (dans le <head>) : applique le thème
 * choisi sans « flash » de la mauvaise couleur au chargement.
 */
export const themeInitScript = `try{var t=localStorage.getItem("${THEME_KEY}");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}`;

function apply(theme: Theme) {
  if (theme === "system") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = theme;
  try {
    if (theme === "system") localStorage.removeItem(THEME_KEY);
    else localStorage.setItem(THEME_KEY, theme);
  } catch {
    // stockage indisponible : le choix vaut pour cette page seulement
  }
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>("system");

  useEffect(() => {
    const current = document.documentElement.dataset.theme;
    if (current === "light" || current === "dark") setTheme(current);
  }, []);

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
