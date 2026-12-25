"use client";

import { chapterProgress, toggleStep, useProgress } from "@/lib/progress";

type Props = { courseId: string; chapterId: string; stepId: string };

export function StepDone({ courseId, chapterId, stepId }: Props) {
  const progress = chapterProgress(useProgress(), courseId, chapterId);
  const done = progress.steps.includes(stepId);
  if (progress.verified.includes(stepId)) {
    return <span className="step-done is-done is-verified">✔ Validée par pipeline check</span>;
  }
  return (
    <button
      type="button"
      className={`step-done ${done ? "is-done" : ""}`}
      aria-pressed={done}
      onClick={() => toggleStep(courseId, chapterId, stepId)}
    >
      {done ? "✓ Étape faite" : "Marquer comme faite"}
    </button>
  );
}
