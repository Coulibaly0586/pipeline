#!/usr/bin/env python3
"""Banc d'essai des cours : rejoue le parcours d'un élève et juge ses étapes.

Pour chaque entrée de bench/plans/<cours>.yaml :
  1. le scénario prépare la machine avec les commandes du cours ;
  2. les vérifications du chapitre sont exécutées comme par la CLI
     (cli/pipeline.py, run_check) et jugées par le vrai code du serveur
     (app.checks.evaluate).

À lancer UNIQUEMENT sur une machine Linux jetable avec Docker (la CI, une VM
de test) : le banc crée des conteneurs et des volumes, utilise les ports 80,
443, 1337, 8080 et 8333, et le chapitre 30 lance les commandes prune du cours.
Hors CI, il exige BENCH_DISPOSABLE=1.

    python bench/run.py                    # le cours Docker
    python bench/run.py --course linux-essentiels
    python bench/run.py --only 32 33       # seulement ces scénarios
    python bench/run.py --keep             # ne pas nettoyer à la fin
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "backend"), str(REPO / "cli"), str(REPO / "bench")]

from app.checks import evaluate  # noqa: E402
from app.content.loader import load_course  # noqa: E402
from extract import extract  # noqa: E402
from pipeline import run_check  # noqa: E402

SCENARIOS = REPO / "bench" / "scenarios"
WORKDIRS = {"docker-dca": "~/nourri", "linux-essentiels": "~/serveur", "devsecops": "~/vigie", "cicd-github-actions": "~/memo-ci", "kubernetes-cka": "~/memo-k8s", "terraform-iac": "~/memo-infra", "git": "~/memo-git", "ansible": "~/memo-ansible", "observabilite": "~/memo-obs", "gitops": "~/memo-gitops", "securite-k8s": "~/memo-secu", "vault": "~/memo-vault", "reseau": "~/memo-reseau", "gitlab-ci": "~/memo-gitlab", "sre": "~/memo-sre", "mission-noteo": "~/noteo", "mission-lumio": "~/lumio", "bash": "~/memo-bash", "python-devops": "~/memo-py", "postgresql": "~/memo-pg", "nginx": "~/memo-nginx", "mission-ardoise": "~/ardoise", "jenkins": "~/memo-jenkins", "mlops": "~/kori", "ml-fondamentaux": "~/ml-bases", "mission-sika": "~/sika", "ml-kubernetes": "~/kori-k8s", "cyber-fondamentaux": "~/cyber-akwaba",
            "cyber-cryptographie": "~/crypto-akwaba", "cyber-identites": "~/identites-akwaba"}


def run_scenario(scenarios: Path, name: str, workdir: Path, env: dict) -> tuple[bool, str]:
    result = subprocess.run(
        ["bash", str(scenarios / f"{name}.sh")],
        cwd=workdir, env=env, capture_output=True, text=True, timeout=1800,
    )
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def select_steps(course, ref: str):
    chapter_id, _, step_id = ref.partition(":")
    chapter = next((c for c in course.chapters if c.id == chapter_id), None)
    if chapter is None:
        raise SystemExit(f"plan : chapitre inconnu {chapter_id!r}")
    steps = [s for s in chapter.steps if not step_id or s.id == step_id]
    if not steps:
        raise SystemExit(f"plan : étape inconnue {ref!r}")
    return chapter, steps


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--course", default="docker-dca", choices=sorted(WORKDIRS), help="cours à rejouer")
    parser.add_argument("--workdir", help="dossier de travail de l'élève (défaut : celui du cours)")
    parser.add_argument("--only", nargs="*", help="scénarios à rejouer (défaut : tous)")
    parser.add_argument("--keep", action="store_true", help="ne pas nettoyer à la fin")
    args = parser.parse_args()

    # Le chapitre 30 rejoue les commandes de nettoyage du cours (container,
    # image et volume prune) : sur une machine de travail, elles supprimeraient
    # des conteneurs et des volumes qui n'ont rien à voir avec le banc.
    if os.environ.get("CI") != "true" and os.environ.get("BENCH_DISPOSABLE") != "1":
        raise SystemExit(
            "Refusé : le banc lance docker container/image/volume prune (chapitre 30).\n"
            "Il ne tourne que sur une machine jetable : la CI, ou une VM de test\n"
            "avec BENCH_DISPOSABLE=1 si tu acceptes de perdre ses conteneurs et volumes arrêtés."
        )

    workdir = Path(os.path.expanduser(args.workdir or WORKDIRS[args.course]))
    if workdir.exists() and any(workdir.iterdir()):
        raise SystemExit(f"{workdir} n'est pas vide : le banc a besoin d'un dossier neuf.")
    workdir.mkdir(parents=True, exist_ok=True)

    course = load_course(REPO / "courses" / args.course)
    plan = yaml.safe_load((REPO / "bench" / "plans" / f"{args.course}.yaml").read_text(encoding="utf-8"))
    scenarios = SCENARIOS / args.course
    if args.only:
        plan = [e for e in plan if str(e["scenario"]) in args.only]

    files = Path(tempfile.mkdtemp(prefix="bench-files-"))
    if args.course == "docker-dca":
        extract(files)  # les autres cours lisent leurs blocs avec bench/block.py
    env = {**os.environ, "BENCH_FILES": str(files), "BENCH_REPO": str(REPO), "BENCH_COURSE": args.course}

    report: list[str] = []
    failures = 0
    try:
        for entry in plan:
            name, expect_fail = str(entry["scenario"]), entry.get("expect") == "fail"
            started = time.monotonic()
            ok, log = run_scenario(scenarios, name, workdir, env)
            duration = f"{time.monotonic() - started:.0f} s"
            if not ok:
                failures += 1
                print(f"\n✘ scénario {name} en échec ({duration})\n{log[-3000:]}")
                report.append(f"| {name} | ❌ scénario en échec | {duration} |")
                break      # la suite du parcours dépend de cet état
            print(f"\n▶ scénario {name} ({duration})")

            results: list[bool] = []
            for ref in entry["checks"]:
                chapter, steps = select_steps(course, ref)
                for step in steps:
                    for check in step.checks:
                        code, out = run_check(check.run, workdir)
                        passed = evaluate(check.expect, code, out)
                        results.append(passed)
                        mark = "PASS" if passed else "FAIL"
                        print(f"  {mark}  {chapter.number:02d} {step.id} | {check.name}"
                              + ("" if passed else f" | code={code} sortie={out.strip()[:120]!r}"))

            if expect_fail:
                good = not all(results)
                verdict = "✅ refusée comme prévu" if good else "❌ acceptée à tort"
            else:
                good = all(results)
                verdict = f"✅ {len(results)}/{len(results)}" if good else f"❌ {results.count(True)}/{len(results)}"
            failures += 0 if good else 1
            report.append(f"| {name} | {verdict} | {duration} |")
    finally:
        if not args.keep:
            if (scenarios / "cleanup.sh").is_file():
                subprocess.run(["bash", str(scenarios / "cleanup.sh")], cwd=workdir, env=env)

    summary = "\n".join([f"## Banc d'essai : {course.title}", "", "| Scénario | Résultat | Durée |", "|---|---|---|", *report])
    print("\n" + summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(summary + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
