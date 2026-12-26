"use client";

import { useState, useTransition } from "react";
import { answerRevisionAction } from "@/app/actions";
import { untilReview } from "@/lib/revision";
import { needsMultipleHint, type RevisionFeedback, type RevisionItem } from "@/lib/types";

/**
 * Une question ratée, à retenter sans pression : correction immédiate, aucune limite.
 * `steps` : nombre de rappels espacés avant qu'elle soit maîtrisée (null si l'API ne l'a pas donné).
 */
export function RevisionCard({ item, steps }: { item: RevisionItem; steps: number | null }) {
  const { question } = item;
  const [answer, setAnswer] = useState<number[]>([]);
  const [feedback, setFeedback] = useState<RevisionFeedback | null>(null);
  const [error, setError] = useState(false);
  const [pending, startTransition] = useTransition();
  const name = `${item.chapter_id}-${question.id}`;

  function toggle(index: number) {
    setFeedback(null);
    setAnswer((current) =>
      question.type === "single"
        ? [index]
        : current.includes(index)
          ? current.filter((i) => i !== index)
          : [...current, index],
    );
  }

  function check() {
    setError(false);
    startTransition(async () => {
      const response = await answerRevisionAction(item.course_id, item.chapter_id, question.id, answer);
      if (response.ok) setFeedback(response.data);
      else setError(true);
    });
  }

  return (
    <li className={`card question revision-card ${feedback ? (feedback.correct ? "is-right" : "is-wrong") : ""}`}>
      <fieldset disabled={pending || feedback?.correct}>
        <legend>
          {question.question}
          {needsMultipleHint(question) && <span className="muted"> · plusieurs réponses</span>}
          {item.streak > 0 && (
            <span className="revision-streak" title="Question déjà retrouvée : on vérifie que tu t'en souviens encore">
              Rappel {item.streak}
              {steps ? `/${steps}` : ""}
            </span>
          )}
        </legend>
        {question.choices.map((choice, index) => {
          const expected = feedback && !feedback.correct && feedback.expected.includes(index);
          return (
            <label key={choice} className={`choice ${expected ? "is-expected" : ""}`}>
              <input
                type={question.type === "single" ? "radio" : "checkbox"}
                name={name}
                checked={answer.includes(index)}
                onChange={() => toggle(index)}
              />
              {choice}
            </label>
          );
        })}
      </fieldset>

      {feedback ? (
        <div className="revision-feedback" role="status">
          <strong>
            {!feedback.correct
              ? "✘ Pas encore."
              : feedback.mastered
                ? "✔ Maîtrisée ! Retrouvée à intervalles croissants : elle sort de ta révision."
                : `✔ Juste ! Elle reviendra ${feedback.next_review_at ? untilReview(feedback.next_review_at) : "plus tard"} pour vérifier que tu t'en souviens${steps ? ` (étape ${feedback.streak} sur ${steps + 1})` : ""}.`}
          </strong>{" "}
          {feedback.explanation}
          {!feedback.correct && (
            <p className="muted">La bonne réponse est surlignée. Relis le chapitre, puis retente.</p>
          )}
        </div>
      ) : (
        <button type="button" className="button" onClick={check} disabled={pending || answer.length === 0}>
          {pending ? "Vérification…" : "Vérifier"}
        </button>
      )}
      {error && <p className="error">Vérification impossible, réessaie.</p>}
    </li>
  );
}
