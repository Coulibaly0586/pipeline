import { redirect } from "next/navigation";
import { getCourse, getCourses } from "@/lib/api";
import { isChapter } from "@/lib/types";

// « Commencer » : premier chapitre disponible du premier cours disponible.
export default async function StartPage() {
  const first = (await getCourses()).find((course) => course.status === "available");
  if (!first) redirect("/#cours");

  const course = await getCourse(first.id);
  const chapter = course?.modules.flatMap((module) => module.entries).find(isChapter);
  redirect(chapter ? `/cours/${first.id}/${chapter.id}` : `/cours/${first.id}`);
}
