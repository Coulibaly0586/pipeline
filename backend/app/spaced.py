"""Révision espacée : quand revoir une question déjà ratée.

Retenter une question tout de suite après l'explication prouve surtout qu'on
vient de lire la réponse. Pour retenir, il faut la retrouver de mémoire, de
plus en plus tard (répétition espacée et pratique du rappel, les deux
techniques jugées « très utiles » par Dunlosky et al., 2013).

Le calendrier se déduit de l'historique des réponses (QuestionOutcome), sans
table de plus. Après une erreur, la question est à revoir tout de suite ;
chaque bonne réponse d'affilée la repousse : 1 jour, 3 jours, 7 jours, puis
21 jours. Une bonne réponse après 21 jours : la question est maîtrisée. Une
erreur, à n'importe quel moment, la remet au début. Une bonne réponse donnée
avant l'échéance (au quiz, par exemple) ne fait pas avancer le calendrier.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta

INTERVALS = (timedelta(days=1), timedelta(days=3), timedelta(days=7), timedelta(days=21))


@dataclass(frozen=True)
class Schedule:
    streak: int  # bonnes réponses d'affilée depuis la dernière erreur
    last_answered_at: datetime
    due_at: datetime | None  # None : maîtrisée, plus rien à revoir

    @property
    def mastered(self) -> bool:
        return self.due_at is None

    def is_due(self, now: datetime) -> bool:
        return self.due_at is not None and self.due_at <= now


def schedule(answers: Iterable[tuple[datetime, bool]]) -> Schedule | None:
    """Calendrier d'une question à partir de ses réponses (date, juste ?) dans l'ordre.

    None si la question n'a jamais été ratée : elle n'entre pas en révision.
    """
    current: Schedule | None = None
    for answered_at, correct in answers:
        if not correct:
            current = Schedule(streak=0, last_answered_at=answered_at, due_at=answered_at)
        elif current is not None and current.is_due(answered_at):
            # Seule une bonne réponse à l'échéance compte : la redonner le jour même n'espace rien
            streak = current.streak + 1
            due = answered_at + INTERVALS[streak - 1] if streak <= len(INTERVALS) else None
            current = Schedule(streak=streak, last_answered_at=answered_at, due_at=due)
    return current
