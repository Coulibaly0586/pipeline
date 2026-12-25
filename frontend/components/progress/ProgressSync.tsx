"use client";

import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { refreshProgressAction } from "@/app/actions";
import { applyServerProgress, importLocalProgress, initProgress, type ProgressStore } from "@/lib/progress";

// Sur une page de chapitre, on relit la progression régulièrement : l'élève
// valide ses étapes dans son terminal (pipeline check) pendant que la page est ouverte.
const CHAPTER_PAGE = /^\/cours\/[^/]+\/[^/]+$/;
const POLL_MS = 10_000;

/** Branche le module de progression sur le serveur quand l'élève est connecté. */
export function ProgressSync({ server }: { server: ProgressStore | null }) {
  // Pendant le rendu : les composants rendus juste après lisent déjà la bonne source.
  initProgress(server);
  const pathname = usePathname();
  const [toast, setToast] = useState<string | null>(null);
  const loggedIn = server !== null;

  useEffect(() => {
    if (loggedIn) void importLocalProgress();
  }, [loggedIn]);

  useEffect(() => {
    if (!loggedIn) return;
    let busy = false;
    const refresh = async () => {
      if (busy || document.visibilityState !== "visible") return;
      busy = true;
      try {
        const next = await refreshProgressAction();
        if (!next) return;
        const fresh = applyServerProgress(next);
        if (fresh.length > 0) {
          setToast(
            fresh.length === 1
              ? "✔ Étape validée depuis ton terminal"
              : `✔ ${fresh.length} étapes validées depuis ton terminal`,
          );
        }
      } finally {
        busy = false;
      }
    };
    // Retour sur l'onglet (après le terminal) : on relit tout de suite
    const onVisible = () => void refresh();
    document.addEventListener("visibilitychange", onVisible);
    window.addEventListener("focus", onVisible);
    const timer = CHAPTER_PAGE.test(pathname) ? window.setInterval(refresh, POLL_MS) : undefined;
    return () => {
      document.removeEventListener("visibilitychange", onVisible);
      window.removeEventListener("focus", onVisible);
      window.clearInterval(timer);
    };
  }, [loggedIn, pathname]);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 6000);
    return () => window.clearTimeout(timer);
  }, [toast]);

  return (
    <div className="live-toast-region" role="status" aria-live="polite">
      {toast && (
        <div className="live-toast">
          {toast} <span className="muted">(pipeline check)</span>
        </div>
      )}
    </div>
  );
}
