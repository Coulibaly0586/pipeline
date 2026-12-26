/** Intervalles de la révision espacée, comme côté API (app/spaced.py). */
export const REVIEW_STEPS = ["1 jour", "3 jours", "7 jours", "21 jours"] as const;

const relative = new Intl.RelativeTimeFormat("fr-FR", { numeric: "auto" });

/** « demain », « dans 3 jours », « dans 5 heures » : quand revient la question. */
export function untilReview(iso: string, now: number = Date.now()): string {
  const hours = (new Date(iso).getTime() - now) / 3_600_000;
  if (hours < 1) return "dans moins d'une heure";
  if (hours < 20) return relative.format(Math.round(hours), "hour");
  return relative.format(Math.max(1, Math.round(hours / 24)), "day");
}
