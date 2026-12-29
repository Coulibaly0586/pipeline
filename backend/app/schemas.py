"""Ce que l'API expose. Les réponses des quiz et les commandes de
vérification ne sortent jamais : l'élève voit CE qui est vérifié, pas COMMENT."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.attempts import ForfeitReason


class ChapterSummary(BaseModel):
    id: str
    number: int
    title: str
    duration_minutes: int
    max_score: int
    step_count: int
    quiz_points: int  # 0 si le chapitre n'a pas de quiz
    projet: bool  # projet final : cahier des charges, sans pas à pas


class ChapterLink(BaseModel):
    id: str
    number: int
    title: str


class SoonEntry(BaseModel):
    title: str


class ModulePublic(BaseModel):
    number: int
    title: str
    description: str
    # Ordre du programme : chapitres disponibles et à venir mélangés
    entries: list[ChapterSummary | SoonEntry]


class MissionOut(BaseModel):
    """Le brief d'une mise en situation."""

    entreprise: str
    demandeur: str
    demande: str
    contraintes: list[str]
    livrables: list[str]
    prerequis: list[str]
    duree_heures: int


class CourseSummary(BaseModel):
    id: str
    kind: str  # « cours » ou « mission » (mise en situation)
    title: str
    description: str
    level: str
    status: str
    icon: str
    fil_rouge: str
    module_count: int
    chapter_count: int  # chapitres disponibles
    total_chapters: int  # disponibles + à venir
    duration_minutes: int  # des chapitres disponibles


class CourseDetail(CourseSummary):
    mission: MissionOut | None
    workdir: str
    codespaces: bool  # le cours se suit dans GitHub Codespaces
    codespaces_note: str | None
    modules: list[ModulePublic]


class StepPublic(BaseModel):
    id: str
    title: str
    points: int
    body: str
    hints: list[str]
    checks: list[str]  # uniquement les intitulés
    imprevu: bool  # mise en situation : un événement qui surgit en cours de mission


class QuizSummary(BaseModel):
    """Les questions ne sont envoyées qu'au démarrage d'une tentative."""

    question_count: int
    points: int


class ModuleRef(BaseModel):
    number: int
    title: str


class ChapterPublic(BaseModel):
    id: str
    course_id: str
    course_kind: str
    course_title: str
    module: ModuleRef
    number: int
    title: str
    duration_minutes: int
    objectives: list[str]
    projet: bool
    theory: str
    steps: list[StepPublic]
    quiz: QuizSummary | None
    practice_points: int
    quiz_points: int
    previous: ChapterLink | None
    next: ChapterLink | None


class QuizQuestionPublic(BaseModel):
    id: str
    type: str
    question: str
    choices: list[str]
    points: int


class QuizStart(BaseModel):
    attempt_id: uuid.UUID
    questions: list[QuizQuestionPublic]
    max_score: int


class QuizSubmission(BaseModel):
    # identifiant de question -> indices des choix cochés
    answers: dict[str, list[int]]


class ForfeitRequest(BaseModel):
    reason: ForfeitReason


class QuestionResult(BaseModel):
    id: str
    correct: bool
    points_earned: int
    expected: list[int]
    explanation: str


class QuizResult(BaseModel):
    status: Literal["submitted", "forfeited"]
    forfeit_reason: str | None = None
    score: int
    max_score: int
    # Vide en cas d'abandon : on ne révèle pas les réponses.
    results: list[QuestionResult] = []


# ---------------------------------------------------------------- Examen blanc

ExamFormatId = Literal["complet", "entrainement"]


class ExamFormat(BaseModel):
    id: ExamFormatId
    title: str
    questions: int
    minutes: int


class ExamHistoryItem(BaseModel):
    attempt_id: uuid.UUID
    format: str
    status: str
    score: int | None
    max_score: int
    started_at: datetime


class ExamInfo(BaseModel):
    course_id: str
    formats: list[ExamFormat]
    pass_percent: int
    question_pool: int  # questions disponibles dans le cours
    attempts_per_day: int | None  # None : élève non connecté
    attempts_left: int | None
    history: list[ExamHistoryItem]


class ExamStartRequest(BaseModel):
    format: ExamFormatId


class ExamQuestionPublic(QuizQuestionPublic):
    chapter_number: int  # l'identifiant (id) est la référence « chapitre/question »


class ExamStart(BaseModel):
    attempt_id: uuid.UUID
    questions: list[ExamQuestionPublic]
    max_score: int
    deadline: datetime  # UTC, décidée par le serveur
    seconds_left: int


class ExamModuleScore(BaseModel):
    number: int
    title: str
    correct: int
    total: int


class ExamResult(BaseModel):
    status: Literal["submitted", "forfeited"]
    forfeit_reason: str | None = None
    score: int
    max_score: int
    percent: int
    passed: bool
    modules: list[ExamModuleScore] = []  # vide en cas d'abandon
    results: list[QuestionResult] = []


class ExamForfeitRequest(BaseModel):
    reason: Literal["visibility", "blur", "fullscreen", "navigation", "timeout"]


# ---------------------------------------------------------------- Révision


class RevisionItem(BaseModel):
    course_id: str
    chapter_id: str
    chapter_number: int
    chapter_title: str
    question: QuizQuestionPublic
    answered_at: datetime  # date de la dernière réponse
    streak: int = 0  # bonnes réponses espacées depuis la dernière erreur (0 : vient d'être ratée)


class RevisionAnswer(BaseModel):
    course_id: str
    chapter_id: str
    question_id: str
    answer: list[int]


class RevisionFeedback(BaseModel):
    correct: bool
    expected: list[int]
    explanation: str
    streak: int = 0
    next_review_at: datetime | None = None  # prochaine révision ; None si maîtrisée
    mastered: bool = False


class RevisionSummary(BaseModel):
    due: int  # à revoir maintenant
    scheduled: int  # programmées plus tard
    mastered: int  # retrouvées à chacun des intervalles
    next_due_at: datetime | None
    # Intervalles de la révision espacée (app/spaced.py), pour que le site les affiche sans les recopier
    intervals_days: list[int]


# ---------------------------------------------------------------- Comptes


class UserPublic(BaseModel):
    id: int
    login: str
    name: str | None
    avatar_url: str | None


class Me(BaseModel):
    user: UserPublic
    quiz_attempts_per_day: int
    is_admin: bool = False  # accès à tout le backoffice
    role: str = "eleve"  # eleve, editeur ou admin
    public_profile: bool = False  # profil public (/u/<login>) activé


class PublicProfileSetting(BaseModel):
    public: bool


class PublicCertificate(BaseModel):
    id: str
    course_id: str
    course_title: str
    issued_at: datetime


class PublicProject(BaseModel):
    course_id: str
    course_title: str
    icon: str
    chapter_id: str
    title: str


class PublicBadge(BaseModel):
    course_id: str
    course_title: str
    icon: str
    module_title: str


class PublicProfile(BaseModel):
    """Le portfolio public d'un élève qui l'a activé : seulement ce qu'il a réussi."""

    login: str
    name: str | None
    avatar_url: str | None
    member_since: datetime
    validated_chapters: int
    certificates: list[PublicCertificate]
    projects: list[PublicProject]
    badges: list[PublicBadge]


class AuthResult(BaseModel):
    token: str
    user: UserPublic


class GitHubCallback(BaseModel):
    code: str
    redirect_uri: str


class DevLogin(BaseModel):
    login: str


class ChapterProgressOut(BaseModel):
    course_id: str
    chapter_id: str
    steps: list[str]
    verified: list[str]  # sous-ensemble de steps validé par pipeline check
    best_quiz: int | None
    attempts_24h: int


class HintRevealIn(BaseModel):
    course_id: str = Field(max_length=100)
    chapter_id: str = Field(max_length=100)
    step_id: str = Field(max_length=100)
    level: int = Field(ge=1, le=20)  # la source (site ou cli) vient de la route, pas du client


class StepUpdate(BaseModel):
    course_id: str
    chapter_id: str
    step_id: str
    done: bool


class ImportItem(BaseModel):
    course_id: str
    chapter_id: str
    steps: list[str]


class ProgressImport(BaseModel):
    items: list[ImportItem]


# ---------------------------------------------------------------- CLI


class CliCheck(BaseModel):
    index: int
    name: str
    run: str  # la commande est envoyée à la CLI, le résultat attendu reste ici


class CliStep(BaseModel):
    index: int  # 1, 2, 3… comme affiché sur le site
    id: str
    title: str
    points: int
    checks: list[CliCheck]
    hints: list[str] = []  # déjà visibles sur le site ; pipeline hint les montre un par un


class CliStepStatus(BaseModel):
    index: int
    id: str
    title: str
    points: int
    verified: bool


class CliChapterStatus(BaseModel):
    number: int
    id: str
    title: str
    steps: list[CliStepStatus]
    quiz_best: int | None
    quiz_points: int


class CliNext(BaseModel):
    chapter_number: int
    chapter_id: str
    chapter_title: str
    step_index: int
    step_id: str
    step_title: str


class CliStatus(BaseModel):
    course_id: str
    title: str
    chapters: list[CliChapterStatus]
    next: CliNext | None  # None : toutes les étapes pratiques sont validées


class CliChapter(BaseModel):
    course_id: str
    chapter_id: str
    number: int
    title: str
    workdir: str
    steps: list[CliStep]


class CheckRun(BaseModel):
    index: int
    exit_code: int
    stdout: str


class VerifyRequest(BaseModel):
    course_id: str
    chapter_id: str
    step_id: str
    results: list[CheckRun]


class CheckVerdict(BaseModel):
    name: str
    passed: bool


class VerifyResult(BaseModel):
    passed: bool
    points: int  # points gagnés (tout ou rien par étape)
    checks: list[CheckVerdict]
    hints: list[str]  # indices de l'étape, envoyés seulement en cas d'échec


# ---------------------------------------------------------------- Administration


class FeedbackComment(BaseModel):
    helpful: bool
    comment: str
    created_at: datetime


class ChapterFeedbackSummary(BaseModel):
    course_id: str
    chapter_id: str
    chapter_number: int | None  # None : chapitre retiré du cours depuis
    chapter_title: str
    helpful: int
    not_helpful: int
    comments: list[FeedbackComment]  # les plus récents d'abord


# ---------------------------------------------------------------- Actualités


class NewsItemOut(BaseModel):
    id: int
    title: str
    url: str
    summary: str
    resume_fr: str | None = None  # résumé en français écrit par Claude, s'il existe
    source: str
    source_name: str
    lang: str
    tags: list[str]
    published_at: datetime


class NewsTagCount(BaseModel):
    tag: str
    count: int


class NewsSourceOut(BaseModel):
    id: str
    name: str
    lang: str


class NewsPage(BaseModel):
    items: list[NewsItemOut]
    total: int
    page: int
    pages: int
    tags: list[NewsTagCount]
    sources: list[NewsSourceOut]
    last_update: datetime | None  # dernier passage du collecteur


# ------------------------------------------------------------- Activité et certificats


class ActivityOut(BaseModel):
    days: list[str]  # dates ISO (heure de Paris) des 12 dernières semaines
    streak: int
    best_streak: int
    active_days: int
    today: str


class CourseCertificateStatus(BaseModel):
    course_id: str
    course_title: str
    validated: int
    total: int
    eligible: bool
    certificate_id: str | None
    issued_at: datetime | None


class CertificateOut(BaseModel):
    id: str
    course_id: str
    course_title: str
    holder_name: str
    holder_login: str
    chapters: int
    hours: float
    quiz_percent: int
    issued_at: datetime
