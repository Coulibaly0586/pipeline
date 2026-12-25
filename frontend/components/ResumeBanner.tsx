"use client";

import Link from "next/link";
import { useEffect } from "react";
import { parseLastChapter, readLastChapterRaw, saveLastChapter, type LastChapter } from "@/lib/resume";
import { useBrowserValue } from "@/lib/useBrowserValue";
import { Icon } from "./Icon";

const pad = (n: number) => String(n).padStart(2, "0");

/** Accueil : « Reprendre » le dernier chapitre ouvert (rien au premier passage). */
export function ResumeBanner() {
  const last = parseLastChapter(useBrowserValue(readLastChapterRaw, null));
  if (!last) return null;
  return (
    <Link href={`/cours/${last.courseId}/${last.chapterId}`} className="resume-banner">
      <span className="resume-icon" aria-hidden>
        <Icon name="play" size={18} />
      </span>
      <span className="resume-text">
        <span className="resume-label">Reprendre là où tu t&apos;es arrêté</span>
        <strong>
          {last.number > 0 && `${pad(last.number)} · `}
          {last.title}
        </strong>
        {last.courseTitle && <span className="muted">{last.courseTitle}</span>}
      </span>
      <span className="resume-arrow" aria-hidden>
        →
      </span>
    </Link>
  );
}

/** Page chapitre : retient ce chapitre comme le dernier consulté. */
export function RememberChapter(chapter: LastChapter) {
  const { courseId, courseTitle, chapterId, number, title } = chapter;
  useEffect(() => {
    saveLastChapter({ courseId, courseTitle, chapterId, number, title });
  }, [courseId, courseTitle, chapterId, number, title]);
  return null;
}
