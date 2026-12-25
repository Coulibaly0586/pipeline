// Calendrier d'activité des 12 dernières semaines (lundi en haut), façon GitHub.
// Rendu côté serveur : aucune dépendance, une grille de cases.

const WEEKS = 12;
const DAY_MS = 86_400_000;
const LABELS = ["lun.", "", "mer.", "", "ven.", "", ""];

const iso = (d: Date) => d.toISOString().slice(0, 10);
const formatter = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "long", timeZone: "UTC" });

export function ActivityHeatmap({ days, today }: { days: string[]; today: string }) {
  const active = new Set(days);
  const end = new Date(`${today}T00:00:00Z`);
  const mondayOffset = (end.getUTCDay() + 6) % 7; // 0 = lundi
  const start = new Date(end.getTime() - (mondayOffset + (WEEKS - 1) * 7) * DAY_MS);

  const weeks = Array.from({ length: WEEKS }, (_, w) =>
    Array.from({ length: 7 }, (_, d) => {
      const date = new Date(start.getTime() + (w * 7 + d) * DAY_MS);
      return { key: iso(date), future: date > end, on: active.has(iso(date)), label: formatter.format(date) };
    }),
  );
  const count = days.length;

  return (
    <div className="heatmap">
      <div className="heatmap-labels" aria-hidden>
        {LABELS.map((label, i) => (
          <span key={i}>{label}</span>
        ))}
      </div>
      <div
        className="heatmap-grid"
        role="img"
        aria-label={`${count} jour${count > 1 ? "s" : ""} d'activité sur les 12 dernières semaines`}
      >
        {weeks.map((week) => (
          <div key={week[0].key} className="heatmap-week">
            {week.map((day) => (
              <span
                key={day.key}
                className={`heatmap-day${day.on ? " is-on" : ""}${day.future ? " is-future" : ""}`}
                title={day.future ? undefined : `${day.label} : ${day.on ? "actif" : "pas d'activité"}`}
              />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}
