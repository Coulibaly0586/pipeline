import { expect, test } from "@playwright/test";

test("robots.txt et sitemap.xml listent les pages publiques", async ({ request }) => {
  const robots = await (await request.get("/robots.txt")).text();
  expect(robots).toContain("Disallow: /admin");
  expect(robots).not.toContain("/certificat"); // l'aperçu LinkedIn des certificats lit robots.txt
  expect(robots).toMatch(/Sitemap: https?:\/\/.+\/sitemap\.xml/);

  const sitemap = await (await request.get("/sitemap.xml")).text();
  expect(sitemap).toContain("/cours/linux-essentiels/02-droits-proprietaires</loc>");
  expect(sitemap).toContain("/cours/docker-dca/examen</loc>");
  expect(sitemap).not.toContain("/profil");
});

test("un cours a une image de partage et des données structurées Course", async ({ page, request }) => {
  await page.goto("/cours/kubernetes-cka");
  const image = await page.locator('meta[property="og:image"]').getAttribute("content");
  expect(image).toContain("/cours/kubernetes-cka/opengraph-image");
  await expect(page.locator('link[rel="canonical"]')).toHaveAttribute("href", /\/cours\/kubernetes-cka$/);

  const response = await request.get(new URL(image!).pathname);
  expect(response.status()).toBe(200);
  expect(response.headers()["content-type"]).toBe("image/png");

  const data = JSON.parse((await page.locator('script[type="application/ld+json"]').textContent())!);
  expect(data["@type"]).toBe("Course");
  expect(data.inLanguage).toBe("fr");
  expect(data.syllabusSections.length).toBeGreaterThan(3);
  await expect(page.locator('meta[property="og:site_name"]')).toHaveAttribute("content", "Pipeline");
  await expect(page.locator('meta[property="og:locale"]')).toHaveAttribute("content", "fr_FR");
});
