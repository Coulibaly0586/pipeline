"use client";

import { useCallback, useEffect, useRef } from "react";
import type { ForfeitReason } from "./types";

type Options = {
  /** Surveillance active (quiz ou examen en cours). */
  active: boolean;
  /** Abandon détecté : la page est encore là, on peut appeler le serveur. */
  onForfeit: (reason: ForfeitReason) => void;
  /** Page fermée ou quittée : seule une « balise » (sendBeacon) peut encore partir. */
  onBeacon: () => void;
};

export function exitFullscreen() {
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
}

/**
 * Le mode examen, partagé par les quiz et l'examen blanc : changer d'onglet,
 * cliquer dans une autre fenêtre, quitter le plein écran, fermer ou quitter
 * la page = abandon. C'est le serveur qui enregistre l'abandon (0 point).
 */
export function useExamGuard({ active, onForfeit, onBeacon }: Options) {
  const fullscreenEnteredRef = useRef(false);

  /** À appeler directement dans le clic « Commencer » (exigence des navigateurs). */
  const enterFullscreen = useCallback(async (element: HTMLElement | null) => {
    fullscreenEnteredRef.current = false;
    try {
      await element?.requestFullscreen({ navigationUI: "hide" });
      fullscreenEnteredRef.current = element !== null;
    } catch {
      // Non supporté (iPhone…) : l'écran couvre quand même toute la page,
      // et la détection d'onglet / de fenêtre reste active.
    }
  }, []);

  useEffect(() => {
    if (!active) return;

    const onVisibility = () => {
      if (document.visibilityState === "hidden") onForfeit("visibility");
    };
    const onBlur = () => onForfeit("blur");
    const onFullscreenChange = () => {
      if (fullscreenEnteredRef.current && !document.fullscreenElement) onForfeit("fullscreen");
    };
    const onBeforeUnload = (event: BeforeUnloadEvent) => event.preventDefault(); // demande confirmation

    // L'élève a pu sortir pendant le chargement des questions.
    if (document.visibilityState === "hidden") onForfeit("visibility");
    else if (fullscreenEnteredRef.current && !document.fullscreenElement) onForfeit("fullscreen");

    document.addEventListener("visibilitychange", onVisibility);
    document.addEventListener("fullscreenchange", onFullscreenChange);
    window.addEventListener("blur", onBlur);
    window.addEventListener("pagehide", onBeacon);
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      document.removeEventListener("fullscreenchange", onFullscreenChange);
      window.removeEventListener("blur", onBlur);
      window.removeEventListener("pagehide", onBeacon);
      window.removeEventListener("beforeunload", onBeforeUnload);
    };
  }, [active, onForfeit, onBeacon]);

  // Navigation interne (bouton Retour) pendant l'épreuve = abandon.
  useEffect(() => () => onBeacon(), [onBeacon]);

  return { enterFullscreen };
}
