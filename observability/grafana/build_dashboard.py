"""Génère dashboards/pipeline.json, le tableau de bord Grafana de Pipeline.

Le tableau de bord est du code : on modifie ce script, on le relance, et on
commite le JSON produit (Grafana le charge au démarrage, sans clic).
    python observability/grafana/build_dashboard.py
"""

import json
from pathlib import Path

DS = {"type": "prometheus", "uid": "prometheus"}
# Un compteur tout neuf n'a qu'un point : increase() n'a encore rien à calculer
NO_DATA = "En attente de trafic"
panels: list[dict] = []
_next_id = iter(range(1, 100))


def target(expr: str, legend: str = "") -> dict:
    return {"datasource": DS, "expr": expr, "legendFormat": legend}


def panel(kind: str, title: str, x: int, y: int, w: int, h: int, targets: list[dict], **extra) -> None:
    panels.append(
        {
            "id": next(_next_id),
            "type": kind,
            "title": title,
            "datasource": DS,
            "gridPos": {"x": x, "y": y, "w": w, "h": h},
            "targets": [{**t, "refId": chr(65 + i)} for i, t in enumerate(targets)],
            **extra,
        }
    )


def row(title: str, y: int) -> None:
    panels.append({"id": next(_next_id), "type": "row", "title": title, "collapsed": False,
                   "gridPos": {"x": 0, "y": y, "w": 24, "h": 1}, "panels": []})


def stat(title: str, x: int, y: int, expr: str, unit: str, description: str, thresholds=None) -> None:
    steps = thresholds or [{"color": "green", "value": None}]
    defaults = {"unit": unit, "noValue": NO_DATA, "thresholds": {"mode": "absolute", "steps": steps}}
    if unit == "short":
        defaults["decimals"] = 0  # increase() extrapole : on compte en unités entières
    panel("stat", title, x, y, 6, 4, [target(expr)], description=description,
          fieldConfig={"defaults": defaults, "overrides": []},
          options={"reduceOptions": {"calcs": ["lastNotNull"]}, "colorMode": "value", "graphMode": "area"})


def series(title: str, x: int, y: int, w: int, targets: list[dict], unit: str, description: str, stack=False) -> None:
    custom = {"lineWidth": 2, "fillOpacity": 15, "showPoints": "never"}
    if stack:
        custom["stacking"] = {"mode": "normal"}
    panel("timeseries", title, x, y, w, 8, targets, description=description,
          fieldConfig={"defaults": {"unit": unit, "decimals": 0 if unit == "short" else None, "custom": custom},
                       "overrides": []},
          options={"legend": {"displayMode": "list", "placement": "bottom"}, "tooltip": {"mode": "multi"}})


REQ = "pipeline_http_requests_total"
DUR = "pipeline_http_request_duration_seconds_bucket"

row("Santé de l'API", 0)
stat("Requêtes par seconde", 0, 1, f"sum(rate({REQ}[5m])) or vector(0)", "reqps",
     "Toutes routes confondues, moyenne sur 5 minutes.")
stat("Erreurs serveur (5xx)", 6, 1,
     f'(sum(rate({REQ}{{status=~"5.."}}[5m])) / sum(rate({REQ}[5m]))) or vector(0)', "percentunit",
     "Part des réponses en erreur 5xx sur 5 minutes. Au-dessus de 1 % : quelque chose casse.",
     [{"color": "green", "value": None}, {"color": "orange", "value": 0.01}, {"color": "red", "value": 0.05}])
stat("Latence p95", 12, 1, f"histogram_quantile(0.95, sum by (le) (rate({DUR}[5m])))", "s",
     "95 % des requêtes répondent plus vite que cette valeur.",
     [{"color": "green", "value": None}, {"color": "orange", "value": 0.5}, {"color": "red", "value": 1}])
stat("Connexions (24 h)", 18, 1, "sum(increase(pipeline_logins_total[24h])) or vector(0)", "short",
     "Connexions réussies, GitHub et développement.")
series("Requêtes par route", 0, 5, 12, [target(f"sum by (route) (rate({REQ}[5m]))", "{{route}}")], "reqps",
       "Le modèle de la route (/api/courses/{course_id}), jamais l'URL réelle : le nombre de séries reste fini.")
series("Latence p95 par route", 12, 5, 12,
       [target(f"histogram_quantile(0.95, sum by (le, route) (rate({DUR}[5m])))", "{{route}}")], "s",
       "Une route lente se repère ici avant que les élèves ne s'en plaignent.")

row("Apprentissage", 13)
series("Étapes vérifiées par pipeline check", 0, 14, 12,
       [target("sum by (result) (increase(pipeline_step_checks_total[1h]))", "{{result}}")], "short",
       "Étapes validées et refusées, par heure.", stack=True)
panel("bargauge", "Chapitres les plus refusés (24 h)", 12, 14, 12, 8,
      [target('topk(10, sum by (chapter) (increase(pipeline_step_checks_total{result="refusee"}[24h])))',
              "{{chapter}}")],
      description="Là où les élèves bloquent : un chapitre à clarifier, ou une vérification trop stricte.",
      options={"orientation": "horizontal", "displayMode": "gradient", "reduceOptions": {"calcs": ["lastNotNull"]}},
      fieldConfig={"defaults": {"unit": "short", "decimals": 0, "noValue": NO_DATA,
                                "color": {"mode": "continuous-YlRd"}}, "overrides": []})
series("Quiz terminés", 0, 22, 8,
       [target("sum by (outcome) (increase(pipeline_quiz_attempts_total[1h]))", "{{outcome}}")], "short",
       "Quiz soumis et abandonnés (mode examen), par heure.", stack=True)
stat("Score moyen aux quiz (24 h)", 8, 22,
     "sum(increase(pipeline_quiz_score_ratio_sum[24h])) / sum(increase(pipeline_quiz_score_ratio_count[24h]))",
     "percentunit", "Part moyenne des points obtenus aux quiz soumis.",
     [{"color": "red", "value": None}, {"color": "orange", "value": 0.5}, {"color": "green", "value": 0.7}])
stat("Avis « utile » (7 jours)", 14, 22,
     'sum(increase(pipeline_feedback_total{helpful="oui"}[7d])) / sum(increase(pipeline_feedback_total[7d]))',
     "percentunit", "Part des avis positifs sur les chapitres. Le détail est sur la page Admin > Avis.",
     [{"color": "red", "value": None}, {"color": "orange", "value": 0.6}, {"color": "green", "value": 0.8}])
panel("piechart", "Examens blancs (24 h)", 20, 22, 4, 8,
      [target("sum by (outcome) (increase(pipeline_exam_attempts_total[24h]))", "{{outcome}}")],
      description="Réussis, échoués, abandonnés, temps écoulé.",
      options={"legend": {"displayMode": "list", "placement": "bottom"}, "pieType": "donut",
               "reduceOptions": {"calcs": ["lastNotNull"]}},
      fieldConfig={"defaults": {"decimals": 0, "noValue": NO_DATA}, "overrides": []})

dashboard = {
    "uid": "pipeline",
    "title": "Pipeline : API et apprentissage",
    "tags": ["pipeline"],
    "timezone": "browser",
    "schemaVersion": 39,
    "refresh": "30s",
    "time": {"from": "now-6h", "to": "now"},
    "panels": panels,
}
out = Path(__file__).with_name("dashboards") / "pipeline.json"
out.write_text(json.dumps(dashboard, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print(f"{out} : {len(panels)} panneaux")
