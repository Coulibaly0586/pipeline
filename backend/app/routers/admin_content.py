"""Backoffice, partie contenu : lire, valider et proposer des modifications de cours.

Ouvert aux éditeurs et aux admins. Rien n'est écrit sur le serveur : une
proposition devient une pull request GitHub, vérifiée par la CI et le banc
d'essai avant d'être fusionnée puis déployée.
"""

import re
import unicodedata
import uuid
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.auth import SessionDep
from app.backoffice import ContentProposal, StaffUser, audit
from app.content.loader import get_catalog
from app.content_editor import (
    GitHubContentDep,
    GitHubContentError,
    PathError,
    check_path,
    list_files,
    read_file,
    scaffold_chapter,
    validate_changes,
)

router = APIRouter(prefix="/api/admin/content", tags=["backoffice : contenu"])

Changes = dict[str, str | None]  # chemin -> nouveau contenu (None = supprimer)


class ContentStatus(BaseModel):
    github_configured: bool
    repo: str
    base: str


class FileEntry(BaseModel):
    path: str
    size: int


class TreeChapter(BaseModel):
    id: str
    number: int
    title: str


class TreeModule(BaseModel):
    index: int
    number: int
    title: str
    chapters: list[TreeChapter]


class TreeCourse(BaseModel):
    id: str
    title: str
    status: str
    modules: list[TreeModule]


class ContentTree(BaseModel):
    courses: list[TreeCourse]
    files: list[FileEntry]


class FileContent(BaseModel):
    path: str
    content: str | None  # None : le fichier n'existe pas encore


class ValidateRequest(BaseModel):
    changes: Changes = Field(max_length=60)


class ValidationResult(BaseModel):
    ok: bool
    errors: list[str]
    summary: str | None = None


class ScaffoldRequest(BaseModel):
    course_id: str = Field(max_length=100)
    module_index: int = Field(ge=0, le=50)
    chapter_id: str = Field(max_length=80)
    title: str = Field(max_length=150)


class ProposalRequest(BaseModel):
    title: str = Field(min_length=5, max_length=150)
    description: str = Field(default="", max_length=5000)
    changes: Changes = Field(min_length=1, max_length=60)


class ProposalOut(BaseModel):
    id: str
    title: str
    author_login: str
    files: list[str]
    pr_number: int
    pr_url: str
    state: str  # open, merged, closed, unknown
    created_at: datetime


@router.get("/status")
def content_status(_: StaffUser, github: GitHubContentDep) -> ContentStatus:
    return ContentStatus(github_configured=github.configured, repo=github.repo, base=github.base)


@router.get("/tree")
def content_tree(_: StaffUser) -> ContentTree:
    courses = [
        TreeCourse(
            id=course.id,
            title=course.title,
            status=course.status,
            modules=[
                TreeModule(
                    index=i,
                    number=module.number,
                    title=module.title,
                    chapters=[TreeChapter(id=c.id, number=c.number, title=c.title) for c in module.chapters],
                )
                for i, module in enumerate(course.modules)
            ],
        )
        for course in get_catalog().values()
    ]
    return ContentTree(courses=courses, files=[FileEntry(**f) for f in list_files()])


@router.get("/file")
def get_file(_: StaffUser, path: Annotated[str, Query(max_length=300)]) -> FileContent:
    try:
        return FileContent(path=check_path(path).as_posix(), content=read_file(path))
    except PathError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/validate")
def validate(request: ValidateRequest, _: StaffUser) -> ValidationResult:
    return ValidationResult(**validate_changes(request.changes))


@router.post("/scaffold/chapter")
def scaffold(request: ScaffoldRequest, _: StaffUser) -> Changes:
    """Fichiers d'un nouveau chapitre (rien n'est écrit : à ajouter au panier puis proposer)."""
    try:
        return scaffold_chapter(request.course_id, request.module_index, request.chapter_id, request.title)
    except PathError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/proposals", status_code=status.HTTP_201_CREATED)
def create_proposal(request: ProposalRequest, user: StaffUser, session: SessionDep, github: GitHubContentDep) -> ProposalOut:
    if not github.configured:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Propositions désactivées : GITHUB_CONTENT_TOKEN n'est pas configuré (voir docs/backoffice.md)",
        )
    result = validate_changes(request.changes)
    if not result["ok"]:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, {"errors": result["errors"]})

    proposal_id = uuid.uuid4()
    ascii_title = unicodedata.normalize("NFKD", request.title).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title).strip("-")[:40] or "contenu"
    branch = f"backoffice/{slug}-{proposal_id.hex[:8]}"
    files = sorted(request.changes)
    body = (
        f"{request.description.strip()}\n\n"
        f"Proposé depuis le backoffice par @{user.login}.\n\n"
        "Fichiers :\n" + "\n".join(f"- `courses/{f}`" + (" (supprimé)" if request.changes[f] is None else "") for f in files)
        + "\n\nValidé par le chargeur des cours avant envoi ; la CI et le banc d'essai vérifient le reste."
    ).strip()
    try:
        pr = github.open_pull_request(request.title, body, branch, request.changes, user.login)
    except GitHubContentError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"GitHub a refusé la proposition : {exc}") from exc

    proposal = ContentProposal(
        id=proposal_id,
        author_id=user.id,
        author_login=user.login,
        title=request.title,
        files=files,
        branch=branch,
        pr_number=pr.number,
        pr_url=pr.url,
    )
    session.add(proposal)
    audit(session, user, "content.propose", f"PR #{pr.number}", title=request.title, files=files)
    session.commit()
    return _out(proposal, "open")


def _out(p: ContentProposal, state: str) -> ProposalOut:
    return ProposalOut(
        id=str(p.id),
        title=p.title,
        author_login=p.author_login,
        files=p.files or [],
        pr_number=p.pr_number,
        pr_url=p.pr_url,
        state=state,
        created_at=p.created_at.replace(tzinfo=UTC),
    )


@router.get("/proposals")
def list_proposals(_: StaffUser, session: SessionDep, github: GitHubContentDep) -> list[ProposalOut]:
    proposals = list(session.scalars(select(ContentProposal).order_by(ContentProposal.created_at.desc()).limit(30)))
    return [_out(p, github.pull_request_state(p.pr_number) if github.configured else "unknown") for p in proposals]
