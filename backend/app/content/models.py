"""Format d'un cours Pipeline (voir docs/format-cours.md).

Ces modèles valident les fichiers de courses/ : une faute de frappe dans un
YAML doit casser la CI, pas la page d'un élève.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class _Strict(BaseModel):
    # Refuse les clés inconnues : "expcet:" au lieu de "expect:" = erreur.
    model_config = ConfigDict(extra="forbid")


class Expect(_Strict):
    """Critères que la sortie d'une commande doit respecter (tous combinés en ET)."""

    exit_code: int | None = None
    equals: str | None = None  # sortie standard, espaces de début/fin ignorés
    contains: str | None = None
    not_contains: str | None = None
    matches: str | None = None  # expression régulière Python
    lt: float | None = None  # la sortie est un nombre strictement inférieur
    gt: float | None = None  # la sortie est un nombre strictement supérieur

    @model_validator(mode="after")
    def _at_least_one(self) -> Expect:
        if all(value is None for value in self.model_dump().values()):
            raise ValueError("expect doit contenir au moins un critère")
        return self

    @model_validator(mode="after")
    def _no_false_positive(self) -> Expect:
        # Une commande en échec (image absente, Docker arrêté…) produit une
        # sortie vide, qui « ne contient pas » le texte : l'étape passerait à tort.
        if self.not_contains is not None and self.exit_code is None:
            raise ValueError(
                "not_contains doit être accompagné de exit_code (souvent 0) : "
                "sinon une commande en échec valide l'étape"
            )
        return self

    @field_validator("matches")
    @classmethod
    def _valid_regex(cls, value: str | None) -> str | None:
        if value is not None:
            re.compile(value)
        return value


class Check(_Strict):
    name: str
    run: str
    expect: Expect = Field(default_factory=lambda: Expect(exit_code=0))


class StepMeta(_Strict):
    """En-tête (front matter) d'un fichier steps/NN-xxx.md."""

    title: str
    points: int = Field(ge=0)
    checks: list[Check] = Field(min_length=1)
    hints: list[str] = []
    # Mise en situation : un événement qui surgit en cours de mission (affiché à part)
    imprevu: bool = False


class Step(StepMeta):
    id: str
    body: str


class QuizQuestion(_Strict):
    id: str
    type: Literal["single", "multiple"]
    question: str
    choices: list[str] = Field(min_length=2)
    answer: list[int] = Field(min_length=1)
    explanation: str
    points: int = Field(default=1, ge=0)

    @model_validator(mode="after")
    def _valid_answer(self) -> QuizQuestion:
        if len(set(self.answer)) != len(self.answer):
            raise ValueError(f"{self.id} : réponse en double dans answer")
        if any(not 0 <= index < len(self.choices) for index in self.answer):
            raise ValueError(f"{self.id} : answer pointe hors de la liste choices")
        if self.type == "single" and len(self.answer) != 1:
            raise ValueError(f"{self.id} : une question 'single' a exactement 1 réponse")
        return self


class Quiz(_Strict):
    questions: list[QuizQuestion] = []

    @model_validator(mode="after")
    def _unique_ids(self) -> Quiz:
        ids = [question.id for question in self.questions]
        if len(set(ids)) != len(ids):
            raise ValueError("identifiants de questions en double")
        return self


class ChapterMeta(_Strict):
    """Contenu de chapter.yaml."""

    title: str
    number: int = Field(ge=0)
    duration_minutes: int = Field(gt=0)
    objectives: list[str] = []
    # Projet final : un cahier des charges sans pas à pas, noté par les vérifications
    projet: bool = False


class Chapter(ChapterMeta):
    id: str
    theory: str
    steps: list[Step]
    quiz: list[QuizQuestion]
    # Projet final : le corrigé (corrige.md, généré par bench/corriges.py), donné une fois le projet validé
    corrige: str | None = None

    @property
    def practice_points(self) -> int:
        return sum(step.points for step in self.steps)

    @property
    def quiz_points(self) -> int:
        return sum(question.points for question in self.quiz)


class SoonChapter(_Strict):
    """Chapitre annoncé dans le programme mais pas encore rédigé."""

    soon: str


class ModuleMeta(_Strict):
    title: str
    description: str
    # Nom d'un dossier de chapters/ (disponible) ou {soon: "Titre"} (à venir).
    chapters: list[str | SoonChapter] = Field(min_length=1)


class MissionBrief(_Strict):
    """Mise en situation : la demande, telle qu'elle arrive en entreprise."""

    entreprise: str  # l'entreprise (fictive) et son activité, en une phrase
    demandeur: str  # qui confie la mission : « Camille Martin, responsable de l'équipe plateforme »
    demande: str  # le message, en Markdown
    contraintes: list[str] = Field(min_length=1)
    livrables: list[str] = Field(min_length=1)
    prerequis: list[str] = []  # les cours conseillés avant (identifiants)
    duree_heures: int = Field(gt=0)


class CourseMeta(_Strict):
    """Contenu de course.yaml."""

    # « mission » : une mise en situation, avec un brief et des jalons au lieu des chapitres
    kind: Literal["cours", "mission"] = "cours"
    mission: MissionBrief | None = None
    title: str
    description: str
    level: Literal["débutant", "intermédiaire", "avancé"]
    status: Literal["available", "soon"] = "available"
    icon: Literal["container", "terminal", "cluster", "infra", "shield", "flow", "branch", "gear", "chart", "sync", "lock", "key", "network", "fox", "pager"]
    fil_rouge: str
    workdir: str
    # Numéro du premier module (le cours Docker commence par un « module 0 : les bases »)
    first_module: int = Field(default=1, ge=0)
    # Le cours se suit dans GitHub Codespaces (.devcontainer/lab) : Docker y est
    # fourni, mais pas systemd. Le site affiche alors « Ouvrir dans Codespaces ».
    codespaces: bool = False
    codespaces_note: str | None = None  # limite à connaître, affichée sous le bouton
    modules: list[ModuleMeta] = Field(min_length=1)

    @model_validator(mode="after")
    def _consistent(self) -> CourseMeta:
        ids = [c for module in self.modules for c in module.chapters if isinstance(c, str)]
        if len(set(ids)) != len(ids):
            raise ValueError("un chapitre apparaît dans plusieurs modules")
        if self.status == "available" and not ids:
            raise ValueError("un cours 'available' doit avoir au moins un chapitre rédigé")
        if self.codespaces_note and not self.codespaces:
            raise ValueError("codespaces_note sans codespaces: true")
        if (self.kind == "mission") != (self.mission is not None):
            raise ValueError("une mise en situation (kind: mission) a un bloc mission, et lui seul")
        return self


class Module(BaseModel):
    number: int
    title: str
    description: str
    # Dans l'ordre du programme : chapitres rédigés et titres à venir mélangés.
    entries: list[Chapter | SoonChapter]

    @property
    def chapters(self) -> list[Chapter]:
        return [entry for entry in self.entries if isinstance(entry, Chapter)]


class Course(BaseModel):
    id: str
    kind: str = "cours"  # « mission » : une mise en situation
    mission: MissionBrief | None = None
    title: str
    description: str
    level: str
    status: str
    icon: str
    fil_rouge: str
    workdir: str
    codespaces: bool = False
    codespaces_note: str | None = None
    modules: list[Module]

    @property
    def chapters(self) -> list[Chapter]:
        return [chapter for module in self.modules for chapter in module.chapters]

    @property
    def total_entries(self) -> int:
        return sum(len(module.entries) for module in self.modules)

    def chapter(self, chapter_id: str) -> Chapter | None:
        return next((c for c in self.chapters if c.id == chapter_id), None)

    def module_of(self, chapter_id: str) -> Module | None:
        return next((m for m in self.modules if any(c.id == chapter_id for c in m.chapters)), None)


class GlossaryEntry(_Strict):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    term: str
    aliases: list[str] = []  # autres formes reconnues dans le texte (pluriel, synonyme)
    definition: str = Field(max_length=280)  # tient dans une infobulle
    see: str | None = None  # "<cours>/<chapitre>" où la notion est expliquée


class Glossary(_Strict):
    entries: list[GlossaryEntry]

    @model_validator(mode="after")
    def _unique(self) -> Glossary:
        ids = [e.id for e in self.entries]
        if len(set(ids)) != len(ids):
            raise ValueError("identifiants en double dans le glossaire")
        words = [w.lower() for e in self.entries for w in (e.term, *e.aliases)]
        duplicates = sorted({w for w in words if words.count(w) > 1})
        if duplicates:
            raise ValueError(f"termes en double dans le glossaire : {', '.join(duplicates)}")
        return self


# ------------------------------------------------------------------ blog

# Les sections obligatoires d'un article « erreur », dans cet ordre
SECTIONS_ERREUR = ("Le symptôme", "La cause", "La solution", "Pour éviter que ça revienne")


class ArticleMeta(_Strict):
    """L'en-tête d'un article : courses/blog/<slug>.md."""

    title: str
    date: date
    type: Literal["erreur", "conseil"]
    resume: str = Field(max_length=220)  # la carte de la liste, et la description pour les moteurs
    cours: str  # le cours lié : logo, couleur, et « pour aller plus loin »
    chapitre: str | None = None  # le chapitre qui explique la notion
    tags: list[str] = []
    auteur: str
    raconte_par: str | None = None  # l'histoire vient de quelqu'un d'autre
    symptome: str | None = None  # le message d'erreur exact, tel qu'on le cherche

    @model_validator(mode="after")
    def _symptome(self) -> ArticleMeta:
        if self.type == "erreur" and not self.symptome:
            raise ValueError("un article « erreur » donne le message exact dans symptome")
        return self


class Article(ArticleMeta):
    slug: str
    body: str
    minutes: int  # temps de lecture estimé

    @model_validator(mode="after")
    def _sections(self) -> Article:
        if self.type == "erreur":
            titres = re.findall(r"^## (.+?)\s*$", self.body, re.M)
            manquantes = [s for s in SECTIONS_ERREUR if s not in titres]
            if manquantes:
                raise ValueError(f"sections manquantes : {', '.join(manquantes)}")
            if [t for t in titres if t in SECTIONS_ERREUR] != list(SECTIONS_ERREUR):
                raise ValueError(f"les sections vont dans cet ordre : {', '.join(SECTIONS_ERREUR)}")
        return self

