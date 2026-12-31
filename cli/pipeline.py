#!/usr/bin/env python3
"""pipeline - valide les étapes pratiques de la plateforme Pipeline.

Installation (sur la VM de travail) :
    mkdir -p ~/.local/bin
    curl -fsSL https://<site>/api/cli/download -o ~/.local/bin/pipeline
    chmod +x ~/.local/bin/pipeline
    grep -qs '.local/bin' ~/.bashrc || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    export PATH="$HOME/.local/bin:$PATH"            # sinon : « pipeline: command not found »

Utilisation :
    pipeline login <jeton> [--site https://<site>]   # jeton : page « Mon profil »
    pipeline check docker-dca 13                      # toutes les étapes du chapitre 13
    pipeline check docker-dca 13 2                    # seulement l'étape 2
    pipeline status                                   # ta progression
    pipeline next                                     # la prochaine étape à faire
    pipeline hint docker-dca 13 2                     # un indice (un de plus à chaque appel)
    pipeline whoami

Aucune dépendance : uniquement la bibliothèque standard de Python 3.8+.
Les commandes de vérification sont exécutées avec bash, dans le dossier de
travail du cours. Seuls leur code de sortie et leur sortie sont envoyés au
serveur, qui décide si l'étape est réussie.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "0.3.0"
CONFIG_FILE = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "pipeline" / "config.json"
DEFAULT_SITE = "http://localhost:3000"
CHECK_TIMEOUT = 120  # secondes par commande (un docker build peut être long)
MAX_OUTPUT = 20_000  # caractères de sortie envoyés au serveur, au maximum

# ----------------------------------------------------------------- affichage

_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def _c(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOR else text


def green(text: str) -> str:
    return _c("32", text)


def red(text: str) -> str:
    return _c("31", text)


def dim(text: str) -> str:
    return _c("2", text)


def bold(text: str) -> str:
    return _c("1", text)


def fail(message: str, code: int = 1) -> int:
    print(red(f"✘ {message}"), file=sys.stderr)
    return code


# ----------------------------------------------------------------- config

def load_config() -> dict:
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(config: dict) -> None:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")
    # Le jeton donne accès au compte : lisible par le seul propriétaire
    CONFIG_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)


# ----------------------------------------------------------------- API

class ApiError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


def api(config: dict, method: str, path: str, body: dict | None = None) -> dict:
    url = config.get("site", DEFAULT_SITE).rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Accept", "application/json")
    request.add_header("User-Agent", f"pipeline-cli/{VERSION}")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    if config.get("token"):
        request.add_header("Authorization", f"Bearer {config['token']}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read()).get("detail", exc.reason)
        except ValueError:
            detail = exc.reason
        raise ApiError(exc.code, str(detail)) from exc
    except urllib.error.URLError as exc:
        raise ApiError(0, f"site injoignable ({url}) : {exc.reason}") from exc


# ----------------------------------------------------------------- vérifications

def run_check(command: str, workdir: Path) -> tuple[int, str]:
    try:
        result = subprocess.run(
            ["bash", "-c", command],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=CHECK_TIMEOUT,
        )
        return result.returncode, result.stdout[:MAX_OUTPUT]
    except subprocess.TimeoutExpired:
        return 124, ""
    except FileNotFoundError:
        raise SystemExit(fail("bash est introuvable sur cette machine."))


def check_step(config: dict, chapter: dict, step: dict, workdir: Path) -> dict:
    # Pas de guillemets identiques imbriqués dans les f-strings : Python < 3.12 les refuse
    title = bold("Étape {}".format(step["index"]))
    points = dim("({} pts)".format(step["points"]))
    print(f"\n{title} · {step['title']} {points}")
    results = []
    for check in step["checks"]:
        exit_code, stdout = run_check(check["run"], workdir)
        results.append({"index": check["index"], "exit_code": exit_code, "stdout": stdout})
    verdict = api(
        config,
        "POST",
        "/api/cli/verify",
        {
            "course_id": chapter["course_id"],
            "chapter_id": chapter["chapter_id"],
            "step_id": step["id"],
            "results": results,
        },
    )
    for check in verdict["checks"]:
        mark = green("✔") if check["passed"] else red("✘")
        print(f"  {mark} {check['name']}")
    if not verdict["passed"] and verdict["hints"]:
        # Les indices se demandent un par un : chercher d'abord, puis un coup de pouce si besoin
        count = len(verdict["hints"])
        command = f"pipeline hint {chapter['course_id']} {chapter['number']} {step['index']}"
        print(dim(f"  → bloqué ? {command}  ({count} indice{'s' if count > 1 else ''}, un à la fois)"))
    return verdict


# ----------------------------------------------------------------- commandes

def cmd_login(args: argparse.Namespace) -> int:
    config = load_config()
    config["token"] = args.token
    if args.site:
        config["site"] = args.site
    try:
        me = api(config, "GET", "/api/cli/whoami")
    except ApiError as exc:
        return fail(f"connexion refusée : {exc}")
    save_config(config)
    print(green(f"✔ Connecté en tant que {me['login']}") + dim(f"  ({config.get('site', DEFAULT_SITE)})"))
    return 0


def cmd_whoami(_: argparse.Namespace) -> int:
    config = load_config()
    if not config.get("token"):
        return fail("pas connecté. Lance : pipeline login <jeton>")
    try:
        me = api(config, "GET", "/api/cli/whoami")
    except ApiError as exc:
        return fail(str(exc))
    print(f"{me['login']}  {dim(config.get('site', DEFAULT_SITE))}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    config = load_config()
    if not config.get("token"):
        return fail("pas connecté. Génère un jeton sur ta page « Mon profil », puis : pipeline login <jeton>")
    try:
        chapter = api(config, "GET", f"/api/cli/chapters/{args.course}/{args.chapter}")
    except ApiError as exc:
        return fail(str(exc))

    workdir = Path(os.path.expanduser(args.workdir or chapter["workdir"]))
    if not workdir.is_dir():
        return fail(f"dossier de travail introuvable : {workdir}  (option --workdir pour en choisir un autre)")

    steps = chapter["steps"]
    if args.step is not None:
        steps = [s for s in steps if s["index"] == args.step]
        if not steps:
            return fail(f"le chapitre {chapter['number']} n'a pas d'étape {args.step}")

    print(bold(f"Chapitre {chapter['number']:02d} · {chapter['title']}") + dim(f"  ({workdir})"))
    earned = total = 0
    try:
        for step in steps:
            verdict = check_step(config, chapter, step, workdir)
            earned += verdict["points"]
            total += step["points"]
    except ApiError as exc:
        return fail(str(exc))

    color = green if earned == total else red
    print(f"\n{bold('Score pratique')} : {color(f'{earned}/{total}')}")
    if earned == total:
        print(green("✔ Étapes validées et enregistrées sur ton compte."))
    else:
        print(dim(f"  Bloqué ? pipeline hint {args.course} {chapter['number']} <étape>"))
    config["last_course"] = args.course
    save_config(config)
    return 0 if earned == total else 1


def bar(done: int, total: int, width: int = 20) -> str:
    filled = round(width * done / total) if total else 0
    return green("█" * filled) + dim("░" * (width - filled))


def connected_config() -> dict | None:
    config = load_config()
    if not config.get("token"):
        fail("pas connecté. Génère un jeton sur ta page « Mon profil », puis : pipeline login <jeton>")
        return None
    return config


def cmd_status(args: argparse.Namespace) -> int:
    config = connected_config()
    if config is None:
        return 1
    course = args.course or config.get("last_course", "docker-dca")
    try:
        status = api(config, "GET", f"/api/cli/status/{course}")
    except ApiError as exc:
        return fail(str(exc))

    chapters = status["chapters"]
    done = sum(s["verified"] for c in chapters for s in c["steps"])
    total = sum(len(c["steps"]) for c in chapters)
    percent = round(100 * done / total) if total else 0
    print(bold(status["title"]) + f"  {bar(done, total)} {done}/{total} étapes validées ({percent} %)\n")
    for chapter in chapters:
        steps = chapter["steps"]
        ok = sum(s["verified"] for s in steps)
        mark = green("✔") if steps and ok == len(steps) else ("·" if ok == 0 else "◐")
        practice = f"{ok}/{len(steps)} étapes" if steps else dim("théorie")
        quiz = (f"quiz {chapter['quiz_best']}/{chapter['quiz_points']}" if chapter["quiz_best"] is not None
                else dim("quiz à faire"))
        title = chapter["title"] if len(chapter["title"]) <= 44 else chapter["title"][:43] + "…"
        print(f" {mark} {chapter['number']:02d}  {title:<45} {practice:<12} {quiz}")
    if status["next"]:
        nxt = status["next"]
        print(dim(f"\nEnsuite : chapitre {nxt['chapter_number']:02d}, étape {nxt['step_index']}  (pipeline next)"))
    else:
        print(green("\n✔ Toutes les étapes pratiques du cours sont validées. Bravo !"))
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    config = connected_config()
    if config is None:
        return 1
    course = args.course or config.get("last_course", "docker-dca")
    try:
        nxt = api(config, "GET", f"/api/cli/status/{course}")["next"]
    except ApiError as exc:
        return fail(str(exc))
    if nxt is None:
        print(green("✔ Tout est validé : il ne reste que les quiz que tu veux améliorer."))
        return 0
    site = config.get("site", DEFAULT_SITE).rstrip("/")
    print(bold(f"Chapitre {nxt['chapter_number']:02d} · {nxt['chapter_title']}"))
    print(f"  Étape {nxt['step_index']} : {nxt['step_title']}")
    print(dim(f"  {site}/cours/{course}/{nxt['chapter_id']}#step-{nxt['step_id']}"))
    command = "pipeline check {} {} {}".format(course, nxt["chapter_number"], nxt["step_index"])
    print(f"\nQuand c'est fait : {bold(command)}")
    return 0


def cmd_hint(args: argparse.Namespace) -> int:
    config = connected_config()
    if config is None:
        return 1
    try:
        chapter = api(config, "GET", f"/api/cli/chapters/{args.course}/{args.chapter}")
    except ApiError as exc:
        return fail(str(exc))
    step = next((s for s in chapter["steps"] if s["index"] == args.step), None)
    if step is None:
        return fail(f"le chapitre {chapter['number']} n'a pas d'étape {args.step}")
    hints = [h.replace("**", "").replace("`", "") for h in step.get("hints", [])]
    if not hints:
        print(dim("Pas d'indice pour cette étape : relis les commandes du cours, tout y est."))
        return 0

    # Un indice à la fois : on n'en révèle pas plus que nécessaire
    key = f"{chapter['course_id']}/{chapter['chapter_id']}/{step['id']}"
    seen = config.setdefault("hints_seen", {})
    shown = len(hints) if args.all else min(seen.get(key, 0) + 1, len(hints))
    seen[key] = max(seen.get(key, 0), shown)
    save_config(config)
    try:  # pour l'équipe pédagogique : repérer les consignes qui demandent des indices
        api(
            config,
            "POST",
            "/api/cli/hints",  # le site ne relaie que /api/cli/* vers l'API
            {
                "course_id": chapter["course_id"],
                "chapter_id": chapter["chapter_id"],
                "step_id": step["id"],
                "level": shown,
            },
        )
    except ApiError:
        pass  # l'indice s'affiche quand même

    print(bold(f"Chapitre {chapter['number']:02d}, étape {step['index']} · {step['title']}"))
    for i, hint in enumerate(hints[:shown], start=1):
        print(f"  {dim(f'Indice {i}/{len(hints)}')}  {hint}")
    if shown < len(hints):
        print(dim("\n  Encore bloqué ? Relance la même commande pour l'indice suivant."))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline", description="Valide tes étapes pratiques Pipeline.")
    parser.add_argument("--version", action="version", version=f"pipeline {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    login = sub.add_parser("login", help="enregistrer ton jeton (page « Mon profil »)")
    login.add_argument("token")
    login.add_argument("--site", help=f"adresse du site (défaut : {DEFAULT_SITE})")
    login.set_defaults(func=cmd_login)

    whoami = sub.add_parser("whoami", help="afficher le compte connecté")
    whoami.set_defaults(func=cmd_whoami)

    check = sub.add_parser("check", help="valider un chapitre ou une étape")
    check.add_argument("course", help="identifiant du cours, ex. docker-dca")
    check.add_argument("chapter", help="numéro du chapitre, ex. 13")
    check.add_argument("step", nargs="?", type=int, help="numéro de l'étape (toutes si absent)")
    check.add_argument("--workdir", help="dossier de travail (défaut : celui du cours, ex. ~/nourri)")
    check.set_defaults(func=cmd_check)

    status = sub.add_parser("status", help="ta progression dans un cours")
    status.add_argument("course", nargs="?", help="identifiant du cours (défaut : le dernier vérifié)")
    status.set_defaults(func=cmd_status)

    nxt = sub.add_parser("next", help="la prochaine étape à valider")
    nxt.add_argument("course", nargs="?", help="identifiant du cours (défaut : le dernier vérifié)")
    nxt.set_defaults(func=cmd_next)

    hint = sub.add_parser("hint", help="un indice pour une étape (un de plus à chaque appel)")
    hint.add_argument("course")
    hint.add_argument("chapter")
    hint.add_argument("step", type=int)
    hint.add_argument("--all", action="store_true", help="afficher tous les indices d'un coup")
    hint.set_defaults(func=cmd_hint)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
