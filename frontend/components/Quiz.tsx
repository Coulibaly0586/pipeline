"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { forfeitQuiz, startQuiz, submitQuiz } from "@/app/actions";
import Link from "next/link";
import { chapterProgress, recordQuizAttempt, recordQuizScore, useProgress } from "@/lib/progress";
import type { ForfeitReason, QuizQuestion, QuizResult } from "@/lib/types";

type Props = {
  courseId: string;
  chapterId: string;
  chapterNumber: number;
  questionCount: number;
  points: number;
  // null = élève non connecté
  attemptsPerDay: number | null;
};

type Phase = "intro" | "starting" | "running" | "submitting" | "done";

const FORFEIT_MESSAGES: Record<ForfeitReason, string> = {
  visibility: "Tu as changé d'onglet ou réduit la fenêtre.",
  blur: "Tu as cliqué en dehors de la page (autre fenêtre ou application).",
  fullscreen: "Tu as quitté le plein écran.",
  navigation: "Tu as quitté ou rechargé la page.",
};

function startErrorMessage(status: number, detail: unknown): string {
  if (status === 401) return "Ta session a expiré : reconnecte-toi pour passer le quiz.";
  if (status === 429 && detail && typeof detail === "object" && "retry_at" in detail) {
    const retry = new Date(String((detail as { retry_at: string }).retry_at));
    const when = retry.toLocaleString("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" });
    return `Tu as utilisé toutes tes tentatives des dernières 24 h. Prochaine tentative : ${when}.`;
  }
  return "Impossible de démarrer le quiz. Réessaie dans un instant.";
}

function exitFullscreen() {
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
}

export function Quiz({ courseId, chapterId, chapterNumber, questionCount, points, attemptsPerDay }: Props) {
  const [phase, setPhase] = useState<Phase>("intro");
  const [accepted, setAccepted] = useState(false);
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, number[]>>({});
  const [result, setResult] = useState<QuizResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const progress = chapterProgress(useProgress(), courseId, chapterId);
  const bestScore = progress.bestQuiz;
  const attemptsLeft = attemptsPerDay === null ? 0 : Math.max(0, attemptsPerDay - progress.attempts24h);
  const stageRef = useRef<HTMLDivElement>(null);
  const attemptRef = useRef<string | null>(null);
  // Une seule source de vérité, lue de façon synchrone par tous les écouteurs :
  // dès qu'elle passe à false, plus aucun abandon ne peut être déclenché.
  const runningRef = useRef(false);
  const fullscreenEnteredRef = useRef(false);

  const forfeit = useCallback(
    async (reason: ForfeitReason) => {
      if (!runningRef.current || !attemptRef.current) return;
      runningRef.current = false;
      setPhase("submitting");
      const response = await forfeitQuiz(attemptRef.current, reason);
      setResult(
        response.ok
          ? response.data
          : { status: "forfeited", forfeit_reason: reason, score: 0, max_score: points, results: [] },
      );
      setPhase("done");
      exitFullscreen();
    },
    [points],
  );

  // Fermeture d'onglet / rechargement : seule une « balise » peut encore partir.
  const beaconForfeit = useCallback(() => {
    if (!runningRef.current || !attemptRef.current) return;
    runningRef.current = false;
    navigator.sendBeacon(`/api/quiz-attempts/${attemptRef.current}/forfeit`);
  }, []);

  // Surveillance active uniquement pendant le quiz.
  useEffect(() => {
    if (phase !== "running") return;

    const onVisibility = () => {
      if (document.visibilityState === "hidden") forfeit("visibility");
    };
    const onBlur = () => forfeit("blur");
    const onFullscreenChange = () => {
      if (fullscreenEnteredRef.current && !document.fullscreenElement) forfeit("fullscreen");
    };
    const onBeforeUnload = (event: BeforeUnloadEvent) => event.preventDefault(); // demande confirmation

    // L'élève a pu sortir pendant le chargement des questions.
    if (document.visibilityState === "hidden") forfeit("visibility");
    else if (fullscreenEnteredRef.current && !document.fullscreenElement) forfeit("fullscreen");

    document.addEventListener("visibilitychange", onVisibility);
    document.addEventListener("fullscreenchange", onFullscreenChange);
    window.addEventListener("blur", onBlur);
    window.addEventListener("pagehide", beaconForfeit);
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      document.removeEventListener("fullscreenchange", onFullscreenChange);
      window.removeEventListener("blur", onBlur);
      window.removeEventListener("pagehide", beaconForfeit);
      window.removeEventListener("beforeunload", onBeforeUnload);
    };
  }, [phase, forfeit, beaconForfeit]);

  // Navigation interne (bouton Retour) pendant le quiz = abandon.
  useEffect(() => () => beaconForfeit(), [beaconForfeit]);

  async function start() {
    setError(null);
    setResult(null);
    setPhase("starting");

    // Le plein écran doit être demandé directement dans le clic.
    fullscreenEnteredRef.current = false;
    try {
      await stageRef.current?.requestFullscreen({ navigationUI: "hide" });
      fullscreenEnteredRef.current = true;
    } catch {
      // Non supporté (iPhone…) : l'écran de quiz couvre quand même toute la page,
      // et la détection d'onglet / de fenêtre reste active.
    }

    const response = await startQuiz(courseId, chapterId);
    if (!response.ok) {
      exitFullscreen();
      setPhase("intro");
      setError(startErrorMessage(response.status, response.detail));
      return;
    }
    recordQuizAttempt(courseId, chapterId);
    attemptRef.current = response.data.attempt_id;
    setQuestions(response.data.questions);
    setAnswers({});
    runningRef.current = true;
    setPhase("running");
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!runningRef.current || !attemptRef.current) return;
    runningRef.current = false;
    setPhase("submitting");
    const response = await submitQuiz(attemptRef.current, answers);
    if (!response.ok && response.status >= 500) {
      // Panne réseau : la tentative reste ouverte, on laisse réessayer.
      runningRef.current = true;
      setPhase("running");
      setError("Envoi impossible, vérifie ta connexion et réessaie.");
      return;
    }
    if (response.ok) recordQuizScore(courseId, chapterId, response.data.score);
    setResult(
      response.ok
        ? response.data
        : { status: "forfeited", forfeit_reason: null, score: 0, max_score: points, results: [] },
    );
    setPhase("done");
    exitFullscreen();
  }

  function toggle(question: QuizQuestion, index: number) {
    setAnswers((previous) => {
      if (question.type === "single") return { ...previous, [question.id]: [index] };
      const current = previous[question.id] ?? [];
      const next = current.includes(index) ? current.filter((i) => i !== index) : [...current, index];
      return { ...previous, [question.id]: next };
    });
  }

  function reset() {
    setPhase("intro");
    setAccepted(false);
    setResult(null);
    setError(null);
  }

  const immersive = phase === "starting" || phase === "running" || phase === "submitting";
  const answeredCount = questions.filter((q) => (answers[q.id] ?? []).length > 0).length;
  const outcomes = new Map(result?.results.map((r) => [r.id, r]));
  const block = (event: React.SyntheticEvent) => immersive && event.preventDefault();

  return (
    <div
      ref={stageRef}
      className={`quiz-stage ${immersive ? "immersive" : ""}`}
      onCopy={block}
      onCut={block}
      onContextMenu={block}
    >
      {phase === "intro" && (
        <div className="card quiz-intro">
          <div className="quiz-intro-head">
            <div>
              <h3>Quiz du chapitre {chapterNumber}</h3>
              <p className="muted">
                {questionCount} questions · {points} points
                {bestScore !== null && ` · meilleur score : ${bestScore}/${points}`}
              </p>
            </div>
            <span className="badge badge-warn">Mode examen</span>
          </div>
          <p>Le quiz se déroule en plein écran, comme un examen surveillé. Une fois lancé :</p>
          <ul className="rules">
            <li>tu ne changes pas d&apos;onglet et tu ne réduis pas la fenêtre ;</li>
            <li>tu ne cliques pas dans une autre fenêtre ou application ;</li>
            <li>tu ne quittes pas le plein écran (touche Échap) ;</li>
            <li>tu ne recharges pas et ne quittes pas la page.</li>
          </ul>
          <p className="rule-penalty">
            ⚠️ Au moindre écart, la tentative est <strong>annulée et notée 0</strong>, sans correction.
          </p>
          {attemptsPerDay === null ? (
            <p className="callout">
              <Link href={`/connexion?next=${encodeURIComponent(`/cours/${courseId}/${chapterId}#quiz`)}`}>
                Connecte-toi
              </Link>{" "}
              pour passer le quiz : ton score est enregistré sur ton compte.
            </p>
          ) : (
            <p className="muted">
              Tentatives restantes sur 24 h : <strong>{attemptsLeft}</strong>/{attemptsPerDay}
            </p>
          )}
          <label className="accept">
            <input type="checkbox" checked={accepted} onChange={(e) => setAccepted(e.target.checked)} />
            J&apos;ai compris, je suis prêt à commencer.
          </label>
          {error && <p className="error">{error}</p>}
          <button
            type="button"
            className="button"
            disabled={!accepted || attemptsPerDay === null || attemptsLeft === 0}
            onClick={start}
          >
            Commencer le quiz
          </button>
        </div>
      )}

      {immersive && (
        <form onSubmit={submit} className="quiz-run">
          <header className="quiz-bar">
            <strong>Quiz · chapitre {chapterNumber}</strong>
            <span className="muted">
              {answeredCount}/{questions.length} répondues
            </span>
            <span className="quiz-bar-warn">Ne quitte pas cet écran</span>
          </header>

          {phase === "starting" && <p className="muted center">Préparation du quiz…</p>}

          {questions.map((question, qIndex) => (
            <fieldset key={question.id} className="card question" disabled={phase !== "running"}>
              <legend>
                {qIndex + 1}. {question.question}
                <span className="muted">
                  {" "}
                  · {question.points} pt{question.points > 1 ? "s" : ""}
                  {question.type === "multiple" ? " · plusieurs réponses" : ""}
                </span>
              </legend>
              {question.choices.map((choice, index) => (
                <label key={choice} className="choice">
                  <input
                    type={question.type === "single" ? "radio" : "checkbox"}
                    name={question.id}
                    checked={(answers[question.id] ?? []).includes(index)}
                    onChange={() => toggle(question, index)}
                  />
                  {choice}
                </label>
              ))}
            </fieldset>
          ))}

          {error && <p className="error">{error}</p>}
          {phase !== "starting" && (
            <button
              type="submit"
              className="button"
              disabled={phase !== "running" || answeredCount < questions.length}
            >
              {phase === "submitting" ? "Correction…" : "Valider mes réponses"}
            </button>
          )}
        </form>
      )}

      {phase === "done" && result && (
        <div className="quiz">
          {result.status === "forfeited" ? (
            <div className="score">
              <span className="score-value">
                0<small>/{result.max_score}</small>
              </span>
              <span>
                <strong>Tentative annulée.</strong>{" "}
                {result.forfeit_reason
                  ? FORFEIT_MESSAGES[result.forfeit_reason]
                  : "Cette tentative était déjà terminée."}
              </span>
            </div>
          ) : (
            <>
              <div className={`score ${result.score === result.max_score ? "perfect" : ""}`}>
                <span className="score-value">
                  {result.score}
                  <small>/{result.max_score}</small>
                </span>
                <span>
                  {result.score === result.max_score
                    ? "Parfait ! Tu maîtrises ce chapitre."
                    : "Relis les explications ci-dessous, puis retente ta chance."}
                </span>
              </div>
              {questions.map((question, qIndex) => {
                const outcome = outcomes.get(question.id);
                return (
                  <div
                    key={question.id}
                    className={`card question ${outcome?.correct ? "correct" : "wrong"}`}
                  >
                    <p className="question-title">
                      {qIndex + 1}. {question.question}
                    </p>
                    {question.choices.map((choice, index) => (
                      <div
                        key={choice}
                        className={`choice ${outcome?.expected.includes(index) ? "expected" : ""}`}
                      >
                        <span aria-hidden>
                          {(answers[question.id] ?? []).includes(index) ? "●" : "○"}
                        </span>
                        {choice}
                      </div>
                    ))}
                    <p className="explanation">
                      {outcome?.correct ? "✅ " : "❌ "}
                      {outcome?.explanation}
                    </p>
                  </div>
                );
              })}
            </>
          )}
          <button type="button" onClick={reset} className="button">
            Nouvelle tentative
          </button>
        </div>
      )}
    </div>
  );
}
