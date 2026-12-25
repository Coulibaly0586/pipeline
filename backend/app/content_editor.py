"""Édition du contenu depuis le backoffice, en GitOps.

Le backoffice ne modifie JAMAIS les fichiers du serveur :
  1. il lit les fichiers déployés (courses/) ;
  2. il valide une modification avec le chargeur des cours lui-même, sur une
     copie temporaire (les mêmes règles que la CI) ;
  3. il l'envoie sous forme de pull request GitHub : la CI et le banc d'essai
     la vérifient, un humain la fusionne, le déploiement la publie.
"""

import re
import shutil
import tempfile
import threading
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Annotated

import httpx
from fastapi import Depends
from pydantic import ValidationError

from app.config import get_settings
from app.content.loader import ContentError, get_catalog, load_course, load_glossary

EDITABLE_SUFFIXES = {".md", ".yaml", ".yml"}
GLOSSARY = "glossaire.yaml"
MAX_FILE_BYTES = 200_000
_SAFE_PART = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class PathError(ValueError):
    pass


def check_path(path: str) -> PurePosixPath:
    """Chemin relatif au dossier des cours, sans « .. » ni caractère exotique."""
    pure = PurePosixPath(path)
    if pure.is_absolute() or not pure.parts or len(pure.parts) > 6:
        raise PathError(f"Chemin refusé : {path}")
    if any(not _SAFE_PART.match(part) for part in pure.parts):
        raise PathError(f"Chemin refusé : {path}")
    if pure.suffix not in EDITABLE_SUFFIXES:
        raise PathError(f"Seuls les fichiers .md et .yaml sont modifiables : {path}")
    return pure


def courses_dir() -> Path:
    return get_settings().courses_dir


def list_files() -> list[dict]:
    root = content_snapshot()
    files = []
    for file in sorted(root.rglob("*")):
        if file.is_file() and file.suffix in EDITABLE_SUFFIXES:
            rel = file.relative_to(root).as_posix()
            files.append({"path": rel, "size": file.stat().st_size})
    return files


def read_file(path: str) -> str | None:
    file = content_snapshot() / check_path(path)
    return file.read_text(encoding="utf-8") if file.is_file() else None


_snapshot_lock = threading.Lock()


@lru_cache
def _make_snapshot() -> Path:
    target = Path(tempfile.mkdtemp(prefix="pipeline-cours-")) / "courses"
    shutil.copytree(courses_dir(), target)
    return target


def content_snapshot() -> Path:
    """Copie de référence des cours sur le disque local, faite une seule fois par processus.

    Le contenu ne change qu'au déploiement (nouveau conteneur) ; en développement,
    l'API redémarre quand courses/ change. Copier depuis un dossier monté (Docker
    Desktop) est lent ; copier cette copie locale est quasi instantané.
    """
    with _snapshot_lock:  # une seule copie, même si plusieurs requêtes arrivent ensemble
        return _make_snapshot()


def validate_changes(changes: dict[str, str | None]) -> dict:
    """Applique les changements sur une copie et charge le contenu, avec les règles de la CI.

    Seuls les cours touchés sont rechargés depuis la copie ; les autres viennent du
    catalogue déjà validé au démarrage. Le glossaire est validé contre l'ensemble.
    """
    errors: list[str] = []
    for path, content in changes.items():
        try:
            pure = check_path(path)
            if len(pure.parts) == 1 and pure.name != GLOSSARY:
                errors.append(f"À la racine des cours, seul {GLOSSARY} est modifiable : {path}")
        except PathError as exc:
            errors.append(str(exc))
        if content is not None and len(content.encode()) > MAX_FILE_BYTES:
            errors.append(f"{path} : fichier trop gros (200 Ko au plus)")
    if errors:
        return {"ok": False, "errors": errors}

    snapshot = content_snapshot()
    touched = {PurePosixPath(path).parts[0] for path in changes if len(PurePosixPath(path).parts) > 1}
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "courses"
        copy.mkdir()
        for course_id in touched:
            if (snapshot / course_id).is_dir():
                shutil.copytree(snapshot / course_id, copy / course_id)
        if (snapshot / GLOSSARY).is_file():
            shutil.copy2(snapshot / GLOSSARY, copy / GLOSSARY)
        for path, content in changes.items():
            target = copy / path
            if content is None:
                target.unlink(missing_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8", newline="\n")
        try:
            catalog = dict(get_catalog())
            for course_id in sorted(touched):
                if (copy / course_id / "course.yaml").is_file():
                    catalog[course_id] = load_course(copy / course_id)
                else:
                    catalog.pop(course_id, None)  # course.yaml supprimé : le cours disparaît
            glossary = load_glossary(copy, catalog)
        except ContentError as exc:
            message = str(exc).replace(str(copy) + "/", "").replace(str(copy) + "\\", "").replace(str(copy), "")
            # Sans les liens vers la documentation de pydantic : seulement ce qui est utile à l'éditeur
            lines = [line for line in message.replace("\\", "/").splitlines() if "errors.pydantic.dev" not in line]
            return {"ok": False, "errors": [" ".join(part.strip() for part in lines if part.strip())]}
        except ValidationError as exc:  # pragma: no cover - le chargeur emballe déjà ces erreurs
            return {"ok": False, "errors": [str(exc)]}
    chapters = sum(len(c.chapters) for c in catalog.values())
    return {
        "ok": True,
        "errors": [],
        "summary": f"{len(catalog)} cours, {chapters} chapitres, {len(glossary.entries)} termes de glossaire : tout est valide.",
    }


def scaffold_chapter(course_id: str, module_index: int, chapter_id: str, title: str) -> dict[str, str]:
    """Fichiers d'un nouveau chapitre, et course.yaml mis à jour pour le référencer."""
    if not re.fullmatch(r"\d{2}-[a-z0-9-]{2,60}", chapter_id):
        raise PathError("Identifiant de chapitre attendu : deux chiffres, un tiret, des minuscules (ex. 09-mon-chapitre)")
    course_yaml = courses_dir() / course_id / "course.yaml"
    if not course_yaml.is_file() or not _SAFE_PART.match(course_id):
        raise PathError(f"Cours inconnu : {course_id}")
    if (courses_dir() / course_id / "chapters" / chapter_id).exists():
        raise PathError(f"Le chapitre {chapter_id} existe déjà")

    course = get_catalog().get(course_id)
    if course is None or not 0 <= module_index < len(course.modules):
        raise PathError("Module inconnu")
    module = course.modules[module_index]
    lines = course_yaml.read_text(encoding="utf-8").splitlines()
    # On insère l'identifiant après le dernier chapitre du module (même indentation)
    anchor = module.entries[-1].id if module.entries else None
    index = next(
        (i for i, line in enumerate(lines) if anchor and re.fullmatch(rf"\s*- {re.escape(anchor)}\s*(#.*)?", line)),
        None,
    )
    if index is None:
        raise PathError("Impossible de placer le chapitre dans course.yaml : ajoute-le à la main")
    indent = lines[index][: len(lines[index]) - len(lines[index].lstrip())]
    lines.insert(index + 1, f"{indent}- {chapter_id}")
    number = int(chapter_id[:2])
    safe_title = title.replace('"', "'").strip() or "Nouveau chapitre"
    base = f"{course_id}/chapters/{chapter_id}"
    return {
        f"{course_id}/course.yaml": "\n".join(lines) + "\n",
        f"{base}/chapter.yaml": (
            f'title: "{safe_title}"\nnumber: {number}\nduration_minutes: 30\nobjectives:\n'
            "  - Premier objectif concret\n"
        ),
        f"{base}/theory.md": f"## {safe_title}\n\nL'essentiel à savoir, en quelques paragraphes.\n",
        f"{base}/steps/01-premiere-etape.md": (
            "---\ntitle: Première étape\npoints: 80\nchecks:\n"
            '  - name: "Le dossier de travail existe"\n    run: |-\n      test -d .\n'
            "hints:\n  - Un indice utile.\n---\n\nCe que l'élève doit faire, avec les commandes.\n"
        ),
        f"{base}/quiz.yaml": (
            "questions:\n  - id: question-1\n    type: single\n    points: 20\n"
            '    question: "Une question ?"\n    choices:\n      - "La bonne réponse"\n'
            '      - "Une mauvaise réponse"\n    answer: [0]\n    explanation: "Pourquoi."\n'
        ),
    }


# ---------------------------------------------------------------- Pull requests GitHub


class GitHubContentError(Exception):
    pass


@dataclass
class PullRequest:
    number: int
    url: str


class GitHubContent:
    """Ouvre une pull request à partir d'un lot de fichiers, en un seul commit (API Git Data)."""

    def __init__(self, token: str, repo: str, base: str, prefix: str, transport: httpx.BaseTransport | None = None):
        self.token = token
        self.repo = repo
        self.base = base
        self.prefix = prefix.strip("/")
        self._transport = transport

    @property
    def configured(self) -> bool:
        return bool(self.token and self.repo)

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url="https://api.github.com",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "pipeline-backoffice",
            },
            timeout=20,
            transport=self._transport,
        )

    def _call(self, client: httpx.Client, method: str, url: str, **kwargs) -> dict:
        response = client.request(method, url, **kwargs)
        if response.status_code >= 400:
            raise GitHubContentError(f"GitHub {method} {url} : HTTP {response.status_code} {response.text[:200]}")
        return response.json()

    def open_pull_request(
        self, title: str, body: str, branch: str, changes: dict[str, str | None], author: str
    ) -> PullRequest:
        repo = f"/repos/{self.repo}"
        with self._client() as client:
            base_sha = self._call(client, "GET", f"{repo}/git/ref/heads/{self.base}")["object"]["sha"]
            base_tree = self._call(client, "GET", f"{repo}/git/commits/{base_sha}")["tree"]["sha"]
            entries = []
            for path, content in sorted(changes.items()):
                entry: dict = {"path": f"{self.prefix}/{path}", "mode": "100644", "type": "blob"}
                if content is None:
                    entry["sha"] = None  # suppression
                else:
                    entry["content"] = content
                entries.append(entry)
            tree = self._call(client, "POST", f"{repo}/git/trees", json={"base_tree": base_tree, "tree": entries})
            message = f"{title}\n\nProposé depuis le backoffice par @{author}."
            commit = self._call(
                client,
                "POST",
                f"{repo}/git/commits",
                json={"message": message, "tree": tree["sha"], "parents": [base_sha]},
            )
            self._call(client, "POST", f"{repo}/git/refs", json={"ref": f"refs/heads/{branch}", "sha": commit["sha"]})
            pr = self._call(
                client,
                "POST",
                f"{repo}/pulls",
                json={"title": title, "head": branch, "base": self.base, "body": body},
            )
        return PullRequest(number=pr["number"], url=pr["html_url"])

    def pull_request_state(self, number: int) -> str:
        """open, merged ou closed (unknown si GitHub ne répond pas)."""
        try:
            with self._client() as client:
                pr = self._call(client, "GET", f"/repos/{self.repo}/pulls/{number}")
        except (GitHubContentError, httpx.HTTPError):
            return "unknown"
        return "merged" if pr.get("merged") else pr.get("state", "unknown")


def get_github_content() -> GitHubContent:
    settings = get_settings()
    return GitHubContent(
        settings.github_content_token,
        settings.github_content_repo,
        settings.github_content_base,
        settings.github_content_prefix,
    )


GitHubContentDep = Annotated[GitHubContent, Depends(get_github_content)]
