from app.content.models import QuizQuestion
from app.schemas import QuestionResult


class UnknownQuestionError(ValueError):
    pass


def grade_quiz(questions: list[QuizQuestion], answers: dict[str, list[int]]) -> list[QuestionResult]:
    """Tout ou rien par question : il faut cocher exactement les bons choix."""
    known = {question.id for question in questions}
    unknown = set(answers) - known
    if unknown:
        raise UnknownQuestionError(f"questions inconnues : {', '.join(sorted(unknown))}")

    results = []
    for question in questions:
        correct = set(answers.get(question.id, [])) == set(question.answer)
        results.append(
            QuestionResult(
                id=question.id,
                correct=correct,
                points_earned=question.points if correct else 0,
                expected=question.answer,
                explanation=question.explanation,
            )
        )
    return results
