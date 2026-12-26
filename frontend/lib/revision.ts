/** « 1 jour, 3 jours, 7 jours puis 21 jours » : les intervalles envoyés par l'API (app/spaced.py). */
export function formatIntervals(days: number[]): string {
  const labels = days.map((d) => `${d} jour${d > 1 ? "s" : ""}`);
  return labels.length > 1 ? `${labels.slice(0, -1).join(", ")} puis ${labels.at(-1)}` : (labels[0] ?? "");
}

const relative = new Intl.RelativeTimeFormat("fr-FR", { numeric: "auto" });

/** « demain », « dans 3 jours », « dans 5 heures » : quand revient la question. */
export function untilReview(iso: string, now: number = Date.now()): string {
  const hours = (new Date(iso).getTime() - now) / 3_600_000;
  if (hours < 1) return "dans moins d'une heure";
  if (hours < 20) return relative.format(Math.round(hours), "hour");
  return relative.format(Math.max(1, Math.round(hours / 24)), "day");
}
