"use client";

/** Imprimer, ou « Enregistrer en PDF » depuis la boîte d'impression du navigateur. */
export function PrintButton() {
  return (
    <button type="button" className="pill pill-ghost" onClick={() => window.print()}>
      Imprimer ou enregistrer en PDF
    </button>
  );
}
