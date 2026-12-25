"use client";

import { useEffect } from "react";
import { importLocalProgress, initProgress, type ProgressStore } from "@/lib/progress";

/** Branche le module de progression sur le serveur quand l'élève est connecté. */
export function ProgressSync({ server }: { server: ProgressStore | null }) {
  // Pendant le rendu : les composants rendus juste après lisent déjà la bonne source.
  initProgress(server);

  useEffect(() => {
    if (server) void importLocalProgress();
  }, [server]);

  return null;
}
