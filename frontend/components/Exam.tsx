"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { forfeitExam, startExam, submitExam } from "@/app/actions";
import {
  needsMultipleHint,
  type ExamForfeitReason,
  type ExamFormatId,
  type ExamInfo,
  type ExamQuestion,
  type ExamResult,
} from "@/lib/types";
import { exitFullscreen, useExamGuard } from "@/lib/useExamGuard";

type Phase = "intro" | "starting" | "running" | "submitting" | "done";

const FORFEIT_MESSAGES: Record<ExamForfeitReason, string> = {
  visibility: "Tu as changé d'onglet ou réduit la fenêtre.",
  blur: "Tu as cliqué en dehors de la page (autre fenêtre ou application).",
  fullscreen: "Tu as quitté le plein écran.",
  navigation: "Tu as quitté ou rechargé la page.",
  timeout: "Le temps était écoulé quand tes réponses sont arrivées.",
};

function clock(seconds: number) {
  const s = Math.max(0, seconds);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function startErrorMessage(status: number, detail: unknown): string {
  if (status === 401) return "Ta session a expiré : reconnecte-toi pour passer l'examen.";
  if (status === 429 && detail && typeof detail === "object" && "retry_at" in detail) {
    const retry = new Date(String((detail as { retry_at: string }).retry_at));
    const when = retry.toLocaleString("fr-FR", { weekday: "long", hour: "2-digit", minute: "2-digit" });
    return `Tu as utilisé tes examens blancs des dernières 24 h. Prochain essai : ${when}.`;
  }
  return "Impossible de démarrer l'examen. Réessaie dans un instant.";
}

export function Exam({ info }: { info: ExamInfo }) {
  const router = useRouter();
  const [format, setFormat] = useState<ExamFormatId>("entrainement");
  const [phase, setPhase] = useState<Phase>("intro");
  const [accepted, setAccepted] = useState(false);
  const [questions, setQuestions] = useState<ExamQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, number[]>>({});
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [confirmEnd, setConfirmEnd] = useState(false);
  const [result, setResult] = useState<ExamResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const stageRef = useRef<HTMLDivElement>(null);
  const attemptRef = useRef<string | null>(null);
  const runningRef = useRef(false);
  const answersRef = useRef(answers); // lu par le minuteur, qui envoie les réponses à zéro
  const endsAtRef = useRef(0);
  useEffect(() => {
    answersRef.current = answers;
  }, [answers]);

  const loggedIn = info.attempts_per_day !== null;
  const chosen = info.formats.find((f) => f.id === format) ?? info.formats[0];
  const forfeitedResult = (reason: ExamForfeitReason | null): ExamResult => ({
    status: "forfeited",
    forfeit_reason: reason,
    score: 0,
    max_score: questions.length,
    percent: 0,
    passed: false,
    modules: [],
    results: [],
  });

  const forfeit = useCallback(async (reason: ExamForfeitReason) => {
    if (!runningRef.current || !attemptRef.current) return;
    runningRef.current = false;
    setPhase("submitting");
    const response = await forfeitExam(attemptRef.current, reason);
    setResult(response.ok ? response.data : null);
    setPhase("done");
    exitFullscreen();
  }, []);

  const beacon = useCallback(() => {
    if (!runningRef.current || !attemptRef.current) return;
    runningRef.current = false;
    navigator.sendBeacon(`/api/exam-attempts/${attemptRef.current}/forfeit`);
  }, []);

  const { enterFullscreen } = useExamGuard({ active: phase === "running", onForfeit: forfeit, onBeacon: beacon });

  const submit = useCallback(async () => {
    if (!runningRef.current || !attemptRef.current) return;
    runningRef.current = false;
    setPhase("submitting");
    const response = await submitExam(attemptRef.current, answersRef.current);
    if (!response.ok && response.status >= 500) {
      runningRef.current = true;
      setPhase("running");
      setError("Envoi impossible, vérifie ta connexion et réessaie.");
      return;
    }
    setResult(response.ok ? response.data : null);
    setPhase("done");
    exitFullscreen();
    router.refresh(); // historique et tentatives restantes à jour
  }, [router]);

  // Compte à rebours : la limite est décidée par le serveur, l'écran ne fait que l'afficher.
  useEffect(() => {
    if (phase !== "running") return;
    const tick = () => {
      const left = Math.round((endsAtRef.current - Date.now()) / 1000);
      setSecondsLeft(left);
      if (left <= 0) void submit(); // temps écoulé : on envoie ce qui est répondu
    };
    const timer = window.setInterval(tick, 1000);
    return () => window.clearInterval(timer);
  }, [phase, submit]);

  async function start() {
    setError(null);
    setResult(null);
    setPhase("starting");
    await enterFullscreen(stageRef.current);
    const response = await startExam(info.course_id, format);
    if (!response.ok) {
      exitFullscreen();
      setPhase("intro");
      setError(startErrorMessage(response.status, response.detail));
      return;
    }
    attemptRef.current = response.data.attempt_id;
    endsAtRef.current = Date.now() + response.data.seconds_left * 1000;
    setSecondsLeft(response.data.seconds_left);
    setQuestions(response.data.questions);
    setAnswers({});
    setConfirmEnd(false);
    runningRef.current = true;
    setPhase("running");
  }

  function toggle(question: ExamQuestion, index: number) {
    setConfirmEnd(false);
    setAnswers((previous) => {
      if (question.type === "single") return { ...previous, [question.id]: [index] };
      const current = previous[question.id] ?? [];
      const next = current.includes(index) ? current.filter((i) => i !== index) : [...current, index];
      return { ...previous, [question.id]: next };
    });
  }

  const immersive = phase === "starting" || phase === "running" || phase === "submitting";
  const answered = questions.filter((q) => (answers[q.id] ?? []).length > 0).length;
  const unanswered = questions.length - answered;
  const shown = result ?? (phase === "done" ? forfeitedResult(null) : null);

  return (
    <div ref={stageRef} className={`quiz-stage ${immersive ? "immersive" : ""}`}>
      {phase === "intro" && (
        <div className="card quiz-intro">
          <div className="quiz-intro-head">
            <div>
              <h2>Choisis ton format</h2>
              <p className="muted">
                Questions tirées au hasard parmi les {info.question_pool} du cours · 1 point par question · réussite à{" "}
                {info.pass_percent} %
              </p>
            </div>
            <span className="badge badge-warn">Mode examen</span>
          </div>

          <div className="exam-formats" role="radiogroup" aria-label="Format de l'examen">
            {info.formats.map((f) => (
              <label key={f.id} className={`exam-format ${format === f.id ? "is-selected" : ""}`}>
                <input
                  type="radio"
                  name="format"
                  value={f.id}
                  checked={format === f.id}
                  onChange={() => setFormat(f.id)}
                />
                <strong>{f.title}</strong>
                <span>
                  {f.questions} questions · {f.minutes} min
                </span>
              </label>
            ))}
          </div>

          <ul className="rules">
            <li>
              le temps est limité à <strong>{chosen.minutes} minutes</strong> : à zéro, tes réponses partent
              automatiquement ;
            </li>
            <li>plein écran obligatoire : pas d&apos;autre onglet, pas d&apos;autre fenêtre ;</li>
            <li>tu peux laisser une question sans réponse (elle vaut 0).</li>
          </ul>
          <p className="rule-penalty">
            ⚠️ Au moindre écart, l&apos;examen est <strong>annulé et noté 0</strong>, sans correction.
          </p>

          {loggedIn ? (
            <p className="muted">
              Examens restants sur 24 h : <strong>{info.attempts_left}</strong>/{info.attempts_per_day}
            </p>
          ) : (
            <p className="callout">
              <Link href={`/connexion?next=${encodeURIComponent(`/cours/${info.course_id}/examen`)}`}>
                Connecte-toi
              </Link>{" "}
              pour passer l&apos;examen blanc : ton score est enregistré sur ton compte.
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
            disabled={!accepted || !loggedIn || info.attempts_left === 0}
            onClick={start}
          >
            Commencer l&apos;examen
          </button>
        </div>
      )}

      {immersive && (
        <form
          className="quiz-run"
          onSubmit={(event) => {
            event.preventDefault();
            if (unanswered > 0 && !confirmEnd) setConfirmEnd(true);
            else void submit();
          }}
        >
          <header className="quiz-bar">
            <strong>{chosen.title}</strong>
            <span className={`exam-timer ${secondsLeft <= 300 ? "is-low" : ""}`} aria-live="off">
              ⏱ {clock(secondsLeft)}
            </span>
            <span className="muted">
              {answered}/{questions.length} répondues
            </span>
            <span className="quiz-bar-warn">Ne quitte pas cet écran</span>
          </header>

          {phase === "starting" && <p className="muted center">Tirage des questions…</p>}

          {questions.map((question, qIndex) => (
            <fieldset key={question.id} className="card question" disabled={phase !== "running"}>
              <legend>
                {qIndex + 1}. {question.question}
                <span className="muted">
                  {" "}
                  · ch. {String(question.chapter_number).padStart(2, "0")}
                  {needsMultipleHint(question) ? " · plusieurs réponses" : ""}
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
          {confirmEnd && (
            <p className="callout" role="alert">
              Il reste {unanswered} question{unanswered > 1 ? "s" : ""} sans réponse. Clique encore pour terminer.
            </p>
          )}
          {phase !== "starting" && (
            <button type="submit" className="button" disabled={phase !== "running"}>
              {phase === "submitting" ? "Correction…" : "Terminer l'examen"}
            </button>
          )}
        </form>
      )}

      {phase === "done" && shown && (
        <ExamResultView
          result={shown}
          questions={questions}
          answers={answers}
          passPercent={info.pass_percent}
          courseId={info.course_id}
          onAgain={() => {
            setPhase("intro");
            setAccepted(false);
            setResult(null);
          }}
        />
      )}
    </div>
  );
}

function ExamResultView({
  result,
  questions,
  answers,
  passPercent,
  courseId,
  onAgain,
}: {
  result: ExamResult;
  questions: ExamQuestion[];
  answers: Record<string, number[]>;
  passPercent: number;
  courseId: string;
  onAgain: () => void;
}) {
  if (result.status === "forfeited") {
    return (
      <div className="quiz">
        <div className="score">
          <span className="score-value">
            0<small>/{result.max_score}</small>
          </span>
          <span>
            <strong>Examen annulé.</strong>{" "}
            {result.forfeit_reason ? FORFEIT_MESSAGES[result.forfeit_reason] : "Cet examen était déjà terminé."}
          </span>
        </div>
        <button type="button" className="button" onClick={onAgain}>
          Retour
        </button>
      </div>
    );
  }

  const byId = new Map(questions.map((q) => [q.id, q]));
  const wrong = result.results.filter((r) => !r.correct);
  return (
    <div className="quiz exam-result">
      <div className={`score ${result.passed ? "perfect" : ""}`}>
        <span className="score-value">
          {result.percent}
          <small> %</small>
        </span>
        <span>
          <strong>{result.passed ? "Réussi !" : "Pas encore."}</strong> {result.score}/{result.max_score} bonnes
          réponses · seuil indicatif : {passPercent} %
        </span>
      </div>

      <h3>Par module</h3>
      <ul className="module-scores">
        {result.modules.map((m) => {
          const percent = Math.round((100 * m.correct) / m.total);
          return (
            <li key={m.number}>
              <span>
                Module {m.number} · {m.title}
              </span>
              <span className="module-bar" aria-hidden>
                <span style={{ width: `${percent}%` }} className={percent >= passPercent ? "is-ok" : "is-ko"} />
              </span>
              <span className="muted">
                {m.correct}/{m.total}
              </span>
            </li>
          );
        })}
      </ul>

      {wrong.length > 0 && (
        <>
          <h3>Tes erreurs ({wrong.length})</h3>
          <p className="muted">
            Elles t&apos;attendent aussi sur ta page <Link href="/revision">Révision</Link>.
          </p>
          <ol className="exam-corrections">
            {wrong.map((r) => {
              const question = byId.get(r.id);
              if (!question) return null;
              const [chapterId] = r.id.split("/");
              const given = answers[r.id] ?? [];
              return (
                <li key={r.id} className="card">
                  <p>
                    <strong>{question.question}</strong>
                  </p>
                  <p className="muted">
                    Ta réponse : {given.length ? given.map((i) => question.choices[i]).join(" ; ") : "aucune"}
                  </p>
                  <p>Bonne réponse : {r.expected.map((i) => question.choices[i]).join(" ; ")}</p>
                  <p className="muted">{r.explanation}</p>
                  <Link href={`/cours/${courseId}/${chapterId}`}>
                    Revoir le chapitre {String(question.chapter_number).padStart(2, "0")} →
                  </Link>
                </li>
              );
            })}
          </ol>
        </>
      )}
      <button type="button" className="button" onClick={onAgain}>
        Retour
      </button>
    </div>
  );
}
