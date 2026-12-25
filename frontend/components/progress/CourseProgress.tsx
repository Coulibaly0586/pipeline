"use client";

import { chapterProgress, useProgress } from "@/lib/progress";

type ChapterInfo = { id: string; step_count: number; has_quiz: boolean };

// Unités de progression : chaque étape + chaque quiz passé au moins une fois.
function count(store: ReturnType<typeof useProgress>, courseId: string, chapters: ChapterInfo[]) {
  let done = 0;
  let total = 0;
  for (const chapter of chapters) {
    const progress = chapterProgress(store, courseId, chapter.id);
    total += chapter.step_count + (chapter.has_quiz ? 1 : 0);
    done += Math.min(progress.steps.length, chapter.step_count);
    if (chapter.has_quiz && progress.bestQuiz !== null) done += 1;
  }
  return { done, total };
}

export function CourseProgress({ courseId, chapters }: { courseId: string; chapters: ChapterInfo[] }) {
  const { done, total } = count(useProgress(), courseId, chapters);
  const percent = total ? Math.round((done / total) * 100) : 0;
  return (
    <div className="course-progress">
      <div className="progress progress-lg">
        <div className="progress-bar" style={{ width: `${percent}%` }} />
      </div>
      <span>
        <strong>{percent} %</strong> du contenu disponible terminé
      </span>
    </div>
  );
}

type BadgeProps = { courseId: string; chapterId: string; stepCount: number; quizPoints: number | null };

export function ChapterBadge({ courseId, chapterId, stepCount, quizPoints }: BadgeProps) {
  const progress = chapterProgress(useProgress(), courseId, chapterId);
  const steps = Math.min(progress.steps.length, stepCount);
  const quizDone = quizPoints === null || progress.bestQuiz !== null;
  if (steps === 0 && progress.bestQuiz === null) return null;
  if (steps === stepCount && quizDone) {
    return <span className="progress-badge is-complete">✓ Terminé</span>;
  }
  return (
    <span className="progress-badge">
      {steps}/{stepCount} étapes
      {progress.bestQuiz !== null && quizPoints !== null && ` · quiz ${progress.bestQuiz}/${quizPoints}`}
    </span>
  );
}
