---
title: Des flux Prefect, planifiés
points: 50
checks:
  - name: "Le serveur Prefect connaît les trois déploiements, dont deux planifiés (la nuit, le lundi)"
    run: |-
      curl -s -X POST http://127.0.0.1:4200/api/deployments/filter -H 'Content-Type: application/json' -d '{}' | python3 -c "
      import json, sys
      d = json.load(sys.stdin)
      planifies = [x['name'] for x in d if any(s['schedule'].get('cron') for s in x.get('schedules', []))]
      print(' '.join(sorted(x['name'] for x in d)), '|', len(planifies), 'planifiés')"
    expect:
      equals: "a-la-demande lundi nuit | 2 planifiés"
  - name: "La notation nocturne, lancée à la main, se termine et réécrit predictions/lot_normal.csv"
    run: |-
      avant=$(stat -c %Y predictions/lot_normal.csv 2> /dev/null || echo 0); sleep 1; docker compose exec -T orchestrateur prefect deployment run notation-nocturne/nuit --watch > /dev/null 2>&1; code=$?; apres=$(stat -c %Y predictions/lot_normal.csv 2> /dev/null || echo 0); [ "$code" = 0 ] && [ "$apres" -gt "$avant" ] && echo "notée" || echo "code $code, fichier réécrit : $([ "$apres" -gt "$avant" ] && echo oui || echo non)"
    expect:
      equals: "notée"
  - name: "L'interface de Prefect reste privée : publiée sur 127.0.0.1 seulement"
    run: |-
      docker compose port prefect 4200
    expect:
      equals: "127.0.0.1:4200"
hints:
  - "Aucun déploiement : docker compose logs orchestrateur. Le processus doit afficher « Your deployments are being served »."
  - "« Connection refused » vers prefect:4200 : PREFECT_API_URL doit pointer http://prefect:4200/api, et le serveur être sain (healthcheck)."
  - "La notation échoue : docker compose logs orchestrateur montre la sortie de noter_lot.py (MLflow doit tourner)."
---

L'orchestrateur tourne dans sa propre image : celle d'entraînement (elle a déjà les scripts, MLflow, DVC), plus Prefect. `orchestration/Dockerfile` :

```dockerfile
# L'orchestrateur : l'image d'entraînement, plus Prefect
FROM kori-entrainement
RUN pip install prefect==3.10.0
```

Les flux, dans `orchestration/flux.py`. Chaque tâche relance un script que tu as déjà écrit : l'orchestrateur **enchaîne**, il ne réécrit rien.

```python
"""Les flux de Kori, orchestrés par Prefect : chaque tâche relance un script du cours."""
import subprocess
import urllib.request

from prefect import flow, serve, task

API = "http://api:8000"


@task(retries=2, retry_delay_seconds=5)
def executer(*commande: str) -> int:
    """Lance une commande ; Prefect garde sa sortie dans les journaux du flux."""
    resultat = subprocess.run(commande, capture_output=True, text=True)
    print(resultat.stdout[-2000:])
    if resultat.returncode not in (0, 1):    # 1 : un refus attendu (barrière, alerte), pas une panne
        raise RuntimeError(f"{commande[1]} : code {resultat.returncode}\n{resultat.stderr[-2000:]}")
    return resultat.returncode


@task
def recharger_api() -> None:
    urllib.request.urlopen(urllib.request.Request(f"{API}/recharger", method="POST"), timeout=30)


@flow(log_prints=True)
def reentrainement(donnees: str = "donnees/prets.csv", evaluation: str = "donnees/evaluation.csv") -> str:
    if executer("python", "entrainement/valider.py", donnees) != 0:
        return "données refusées"
    sortie = subprocess.run(["python", "entrainement/entrainer.py", "--donnees", donnees],
                            capture_output=True, text=True, check=True).stdout
    version = next(l.split()[-1] for l in sortie.splitlines() if l.startswith("modèle risque-credit version"))
    if executer("python", "entrainement/promouvoir.py", version, "--evaluation", evaluation) != 0:
        return f"v{version} refusée par la barrière"
    recharger_api()
    return f"v{version} promue"


@flow(log_prints=True)
def notation_nocturne(lot: str = "donnees/lot_normal.csv") -> None:
    executer("python", "entrainement/noter_lot.py", lot)


@flow(log_prints=True)
def surveillance_hebdomadaire(issues: str = "donnees/issues_lot_saison_seche.csv") -> str:
    # à toi (étape suivante) : lancer performance_reelle.py sur le journal et ces issues ;
    #         code 0 : renvoyer "calibration correcte" ; sinon : lancer le sous-flux reentrainement()
    raise NotImplementedError("surveillance_hebdomadaire")   # à toi : à remplacer


if __name__ == "__main__":
    serve(
        notation_nocturne.to_deployment(name="nuit", cron="0 2 * * *"),
        surveillance_hebdomadaire.to_deployment(name="lundi", cron="0 6 * * 1"),
        reentrainement.to_deployment(name="a-la-demande"),
    )
```

Deux services de plus dans `compose.yaml`, avant le `volumes:` final (et ajoute `prefect:` à la liste des volumes, sous `mlflow:`) :

```yaml
  prefect:
    image: prefecthq/prefect:3.10.0-python3.12
    command: prefect server start --host 0.0.0.0
    environment:
      PREFECT_SERVER_API_HOST: 0.0.0.0
    volumes:
      - prefect:/root/.prefect
    ports:
      - "127.0.0.1:4200:4200"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:4200/api/health')"]
      interval: 5s
      retries: 30

  orchestrateur:
    build: ./orchestration
    image: kori-orchestrateur
    command: python orchestration/flux.py
    user: "${UID:?UID manquant dans .env}:${GID:?GID manquant dans .env}"
    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      PREFECT_API_URL: http://prefect:4200/api
      USER: kori
    volumes:
      - .:/travail
    depends_on:
      prefect:
        condition: service_healthy
      api:
        condition: service_healthy
```

```bash
cd ~/kori
docker compose up -d --build --wait
docker compose logs orchestrateur --tail 12     # les trois déploiements servis
docker compose exec -T orchestrateur prefect deployment run notation-nocturne/nuit --watch
```

Ouvre l'interface (http://127.0.0.1:4200, par le tunnel SSH `-L 4200:127.0.0.1:4200`) : chaque exécution y est gardée, avec ses tâches, leur durée, leur sortie. Cette nuit à 2 h, la notation se lancera seule.

> `retries=2` sur la tâche `executer` : si MLflow redémarre au mauvais moment, Prefect réessaie deux fois, cinq secondes plus tard, avant de déclarer l'échec. Le code 1 des scripts (un refus de la barrière, une alerte) n'est pas une panne : la tâche le renvoie au flux, qui décide quoi en faire.
