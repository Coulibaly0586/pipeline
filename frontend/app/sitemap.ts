import type { MetadataRoute } from "next";
import { getAllCourses, getBlog, getCourse } from "@/lib/api";
import { siteUrl } from "@/lib/site";
import { isChapter } from "@/lib/types";

export const dynamic = "force-dynamic"; // l'API n'existe pas pendant `docker build`

/** Toutes les pages publiques : accueil, liste des cours, cours disponibles, chapitres, examens blancs et blog. */
export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const base = siteUrl();
  const pages: MetadataRoute.Sitemap = [
    { url: base, changeFrequency: "weekly", priority: 1 },
    { url: `${base}/cours`, changeFrequency: "weekly", priority: 0.9 },
    { url: `${base}/commencer`, changeFrequency: "monthly", priority: 0.8 },
    { url: `${base}/veille`, changeFrequency: "daily", priority: 0.6 },
    { url: `${base}/blog`, changeFrequency: "weekly", priority: 0.7 },
    { url: `${base}/missions`, changeFrequency: "weekly", priority: 0.8 },
    { url: `${base}/glossaire`, changeFrequency: "monthly", priority: 0.5 },
    { url: `${base}/a-propos`, changeFrequency: "yearly", priority: 0.3 },
  ];
  const available = (await getAllCourses()).filter((c) => c.status === "available");
  const courses = await Promise.all(available.map((c) => getCourse(c.id)));
  for (const course of courses) {
    if (!course) continue;
    pages.push({ url: `${base}/cours/${course.id}`, changeFrequency: "weekly", priority: 0.9 });
    if (course.kind === "cours") pages.push({ url: `${base}/cours/${course.id}/examen`, changeFrequency: "monthly", priority: 0.5 });
    for (const chapter of course.modules.flatMap((m) => m.entries).filter(isChapter)) {
      pages.push({ url: `${base}/cours/${course.id}/${chapter.id}`, changeFrequency: "monthly", priority: 0.7 });
    }
  }
  for (const article of (await getBlog())?.articles ?? []) {
    pages.push({ url: `${base}/blog/${article.slug}`, lastModified: article.date, changeFrequency: "monthly", priority: 0.6 });
  }
  return pages;
}
