import { expect, test } from "@playwright/test";

test("le blog s'ouvre depuis l'en-tête, filtre par type et par technologie", async ({ page }) => {
  await page.goto("/");
  await page.locator("header").getByRole("link", { name: "Blog", exact: true }).click();
  await expect(page).toHaveURL(/\/blog$/);
  await expect(page.locator("h1")).toHaveText("Le blog");
  const toutes = await page.locator(".blog-card").count();
  expect(toutes).toBeGreaterThanOrEqual(6);

  await page.getByRole("navigation", { name: "Type d'article" }).getByRole("link", { name: "Conseils" }).click();
  await expect(page).toHaveURL(/type=conseil/);
  await expect(page.getByRole("link", { name: "Conseils" })).toHaveAttribute("aria-current", "page");
  for (const badge of await page.locator(".blog-card .blog-type").all()) await expect(badge).toHaveText("Conseil");

  await page.goto("/blog");
  await page.getByRole("navigation", { name: "Technologie" }).getByRole("link", { name: /Vault/ }).click();
  await expect(page).toHaveURL(/cours=vault/);
  for (const foot of await page.locator(".blog-card-foot").all()) await expect(foot).toContainText("Vault");
});

test("la recherche du blog trouve un article par son message d'erreur", async ({ page }) => {
  await page.goto("/blog");
  await page.getByLabel("Rechercher dans le blog").fill("no such host");
  await page.getByLabel("Rechercher dans le blog").press("Enter");
  await expect(page).toHaveURL(/q=no\+such\+host/);
  await expect(page.locator(".blog-card")).toHaveCount(1);
  await expect(page.locator(".blog-card h3")).toContainText("GitLab");
});

test("un article : le message, les sections, et le chapitre pour aller plus loin", async ({ page }) => {
  await page.goto("/blog/nginx-504-conteneur-recree");
  await expect(page.locator("h1")).toHaveText("nginx renvoie 504 alors que l'application est arrêtée");
  await expect(page.locator(".article-symptome code")).toContainText("upstream timed out");
  for (const titre of ["Le symptôme", "La cause", "La solution", "Pour éviter que ça revienne"]) {
    await expect(page.getByRole("heading", { name: titre })).toBeVisible();
  }
  await page.getByRole("link", { name: "Ouvrir le chapitre →" }).click();
  await expect(page).toHaveURL(/\/cours\/reseau\/04-http$/);
  // Et le chapitre renvoie au blog
  await expect(page.getByRole("heading", { name: "Erreurs et conseils du blog" })).toBeVisible();
  // Le chapitre peut citer plusieurs articles : on cherche celui qu'on vient de lire
  await expect(page.locator(".chapter-blog .blog-card", { hasText: "nginx renvoie 504" })).toBeVisible();
});

test("un article inconnu donne une page 404", async ({ page }) => {
  const response = await page.goto("/blog/cet-article-n-existe-pas");
  expect(response?.status()).toBe(404);
});
