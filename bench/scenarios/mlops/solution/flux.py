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
    if executer("python", "entrainement/performance_reelle.py", "journal/predictions.jsonl", issues) == 0:
        return "calibration correcte"
    return reentrainement()


if __name__ == "__main__":
    serve(
        notation_nocturne.to_deployment(name="nuit", cron="0 2 * * *"),
        surveillance_hebdomadaire.to_deployment(name="lundi", cron="0 6 * * 1"),
        reentrainement.to_deployment(name="a-la-demande"),
    )
