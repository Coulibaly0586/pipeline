import { getCourse } from "@/lib/api";
import { clip, ogCard, ogSize } from "@/lib/og";

// L'API n'existe pas pendant `docker build` : image générée à la demande
export const dynamic = "force-dynamic";
export const alt = "Cours Pipeline";
export const size = ogSize;
export const contentType = "image/png";

export default async function Image({ params }: { params: Promise<{ courseId: string }> }) {
  const course = await getCourse((await params).courseId);
  if (!course) return ogCard({ eyebrow: "Cours", title: "Cours introuvable" });
  const hours = Math.max(1, Math.round(course.duration_minutes / 60));
  return ogCard({
    eyebrow: `Cours · ${course.level}`,
    title: course.title,
    subtitle: clip(course.description),
    tone: course.icon,
    footer: `${course.chapter_count} chapitres · environ ${hours} h de pratique · projet fil rouge : ${clip(course.fil_rouge.split(" - ")[0], 40)}`,
  });
}
