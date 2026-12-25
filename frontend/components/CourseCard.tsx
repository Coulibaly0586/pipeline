import Link from "next/link";
import type { CourseSummary } from "@/lib/types";
import { CourseIcon } from "./CourseIcon";

export function formatDuration(minutes: number): string {
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  return rest ? `${hours} h ${String(rest).padStart(2, "0")}` : `${hours} h`;
}

export function CourseCard({ course }: { course: CourseSummary }) {
  const available = course.status === "available";
  const content = (
    <>
      <div className={`course-banner tone-${course.icon}`}>
        <CourseIcon name={course.icon} size={44} />
        {!available && <span className="badge badge-soon">Bientôt</span>}
      </div>
      <div className="course-body">
        <span className="tag">{course.level}</span>
        <h3>{course.title}</h3>
        <p>{course.description}</p>
        <p className="course-meta">
          {course.module_count} modules · {course.total_chapters} chapitres
          {available &&
            course.chapter_count < course.total_chapters &&
            ` · ${course.chapter_count} disponible${course.chapter_count > 1 ? "s" : ""}`}
          {available && course.duration_minutes > 0 && ` · ${formatDuration(course.duration_minutes)}`}
        </p>
        <span className={`pill ${available ? "" : "pill-muted"}`}>
          {available ? "Voir le cours →" : "Voir le programme"}
        </span>
      </div>
    </>
  );
  return (
    <Link href={`/cours/${course.id}`} className={`course-card ${available ? "" : "is-soon"}`}>
      {content}
    </Link>
  );
}
