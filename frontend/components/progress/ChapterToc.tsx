"use client";

import { useEffect, useState } from "react";
import { chapterProgress, useProgress } from "@/lib/progress";

type Props = {
  courseId: string;
  chapterId: string;
  steps: { id: string; title: string }[];
  quizPoints: number | null;
  projet?: boolean;
};

// Sommaire « Sur cette page » : suit le défilement et montre la progression.
export function ChapterToc({ courseId, chapterId, steps, quizPoints, projet = false }: Props) {
  const progress = chapterProgress(useProgress(), courseId, chapterId);
  const [active, setActive] = useState<string | null>(null);

  const sections = [
    { id: "essentiel", label: projet ? "Le contexte" : "L'essentiel" },
    ...steps.map((step, i) => ({ id: `step-${step.id}`, label: `${i + 1}. ${step.title}` })),
    ...(quizPoints !== null ? [{ id: "quiz", label: "Quiz" }] : []),
  ];

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting);
        if (visible.length > 0) setActive(visible[0].target.id);
      },
      { rootMargin: "-80px 0px -65% 0px" },
    );
    for (const section of sections) {
      const element = document.getElementById(section.id);
      if (element) observer.observe(element);
    }
    return () => observer.disconnect();
    // les sections ne changent pas pendant la vie de la page
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const done = steps.filter((s) => progress.steps.includes(s.id)).length;
  const percent = steps.length ? Math.round((done / steps.length) * 100) : 0;

  return (
    <nav className="toc" aria-label="Sur cette page">
      <p className="toc-title">Sur cette page</p>
      <div
        className="progress"
        role="progressbar"
        aria-label={`${done} étapes sur ${steps.length}`}
        aria-valuemin={0}
        aria-valuemax={steps.length}
        aria-valuenow={done}
      >
        <div className="progress-bar" style={{ width: `${percent}%` }} />
      </div>
      <p className="toc-meta">
        {done}/{steps.length} étapes
        {quizPoints !== null &&
          ` · quiz ${progress.bestQuiz === null ? "à faire" : `${progress.bestQuiz}/${quizPoints}`}`}
      </p>
      <ol>
        {sections.map((section) => {
          const stepId = section.id.startsWith("step-") ? section.id.slice(5) : null;
          const isDone =
            (stepId && progress.steps.includes(stepId)) ||
            (section.id === "quiz" && progress.bestQuiz !== null);
          return (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                className={`${active === section.id ? "is-active" : ""} ${isDone ? "is-done" : ""}`}
              >
                {section.label}
              </a>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
