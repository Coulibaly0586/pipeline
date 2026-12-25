#!/usr/bin/env python3
"""Vérifie que chaque image Docker citée dans les cours existe encore.

Une image retirée d'un registre (c'est arrivé à minio/minio) casse un
chapitre sans qu'aucune ligne du dépôt ne change. Ce contrôle interroge les
registres sans rien télécharger (docker buildx imagetools inspect).

    python bench/images.py            # toutes les images
    python bench/images.py --list     # seulement les lister
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import CHAPTERS, fenced  # noqa: E402

REF = re.compile(r"^[a-z0-9]+(?:[._/-][a-z0-9]+)*:[A-Za-z0-9][A-Za-z0-9._-]*$")
# Options de docker run / pull / create qui prennent une valeur
VALUE_OPTS = {"-p", "--publish", "-v", "--volume", "-e", "--env", "--name", "-l", "--label", "--network",
              "--net", "-w", "--workdir", "--mount", "-u", "--user", "--restart", "--memory", "-m", "--cpus",
              "--entrypoint", "--log-driver", "--log-opt", "--tmpfs", "--add-host", "--platform", "-h",
              "--hostname", "--ip", "--dns", "--health-cmd", "--pids-limit", "--cap-add", "--cap-drop",
              "--security-opt", "--ulimit", "--env-file", "--cidfile", "--pid", "--ipc", "--userns", "-f",
              "--filter", "--format", "--stop-signal", "--device"}
LOCAL = ("nourri-", "localhost", "registry.nourri.local", "registre/", "127.0.0.1")


def is_public(ref: str) -> bool:
    return bool(REF.match(ref)) and not ref.startswith(LOCAL) and not ref.split(":")[0].isdigit()


def from_shell(text: str) -> set[str]:
    found = set()
    joined = re.sub(r"\\\n\s*", " ", text)
    for line in joined.splitlines():
        m = re.search(r"\bdocker\s+(?:container\s+)?(run|pull|create)\b(.*)", line)
        if not m:
            continue
        tokens = m.group(2).split()
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in VALUE_OPTS:
                i += 2
                continue
            if tok.startswith("-"):
                i += 1
                continue
            if is_public(tok):
                found.add(tok)
            break          # le premier argument positionnel est l'image
    return found


def collect() -> dict[str, set[str]]:
    images: dict[str, set[str]] = defaultdict(set)
    for path in sorted(CHAPTERS.rglob("*.md")):
        where = path.relative_to(CHAPTERS).parts[0]
        for lang, body in fenced(path):
            refs: set[str] = set()
            if lang == "dockerfile":
                refs |= {m for m in re.findall(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)", body, re.M) if is_public(m)}
                refs |= {m for m in re.findall(r"^#\s*syntax=(\S+)", body, re.M) if is_public(m)}
            elif lang in ("yaml", "yml"):
                refs |= {m for m in re.findall(r"^\s*image:\s*[\"']?([^\s\"']+)", body, re.M) if is_public(m)}
            elif lang in ("bash", "sh", ""):
                refs |= from_shell(body)
            for ref in refs:
                images[ref].add(where)
    return images


def exists(ref: str) -> tuple[bool, str]:
    result = subprocess.run(["docker", "buildx", "imagetools", "inspect", ref],
                            capture_output=True, text=True, timeout=120)
    lines = (result.stderr or result.stdout).strip().splitlines()
    return result.returncode == 0, lines[-1] if lines else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="lister sans interroger les registres")
    args = parser.parse_args()

    images = collect()
    missing = []
    for ref in sorted(images):
        chapters = ", ".join(sorted(images[ref]))
        if args.list:
            print(f"{ref:40} {chapters}")
            continue
        ok, detail = exists(ref)
        print(f"  {'OK  ' if ok else 'ABSENTE'}  {ref:40} {chapters}")
        if not ok:
            missing.append((ref, chapters, detail))
    print(f"\n{len(images)} images citées dans les cours")
    for ref, chapters, detail in missing:
        print(f"✘ {ref} (chapitres : {chapters}) : {detail}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
