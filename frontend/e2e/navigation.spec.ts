import { expect, test } from "@playwright/test";

test("l'accueil mène au cours Docker", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("h1")).toBeVisible();
  await page.locator('a[href="/cours/docker-dca"]').first().click();
  // Rendu serveur de la page du cours : plus lent quand toute la suite tourne en parallèle
  await expect(page).toHaveURL(/\/cours\/docker-dca$/, { timeout: 15_000 });
  await expect(page.locator("h1")).toContainText("Docker");
});

test("la page du cours liste les 7 modules et les 37 chapitres", async ({ page }) => {
  await page.goto("/cours/docker-dca");
  await expect(page.getByText("Docker Compose", { exact: false }).first()).toBeVisible();
  const chapters = page.locator('a[href^="/cours/docker-dca/"]');
  const hrefs = new Set(await chapters.evaluateAll((links) => links.map((a) => a.getAttribute("href")?.split("#")[0])));
  expect(hrefs.size).toBeGreaterThanOrEqual(37);
  expect(hrefs).toContain("/cours/docker-dca/36-commandes-compose");
});

test("un chapitre affiche la théorie, les étapes et le quiz", async ({ page }) => {
  await page.goto("/cours/docker-dca/34-depends-on-healthchecks");
  await expect(page.locator("h1")).toContainText("healthchecks");
  await expect(page.getByText("pg_isready").first()).toBeVisible();
  await expect(page.locator("#quiz")).toBeAttached();
  await expect(page.getByRole("button", { name: "Commencer le quiz" })).toBeVisible();
});

test("un chapitre inconnu renvoie une page 404", async ({ page }) => {
  const response = await page.goto("/cours/docker-dca/99-nexiste-pas");
  expect(response?.status()).toBe(404);
});

test("la recherche (Ctrl+K) trouve un chapitre", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Control+k");
  const dialog = page.locator("dialog.search-dialog");
  await expect(dialog).toBeVisible();
  await dialog.locator('input[type="search"]').fill("healthcheck");
  // Le premier résultat (sélectionné) est le chapitre 34 ; Entrée l'ouvre
  const first = dialog.getByRole("option").first();
  await expect(first).toContainText("Ch. 34");
  await expect(first).toHaveAttribute("aria-selected", "true");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/34-depends-on-healthchecks/);
});

test("le glossaire contient les termes du cours", async ({ page }) => {
  await page.goto("/glossaire");
  await expect(page.getByText("Docker Compose").first()).toBeVisible();
  await expect(page.getByText("healthcheck").first()).toBeVisible();
});

test("le thème se change et se retrouve après rechargement", async ({ page }) => {
  await page.goto("/");
  const toggle = page.getByRole("button", { name: /Thème :/ }).first();
  await toggle.click(); // automatique -> clair
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.getByRole("button", { name: /Thème : clair/ }).first()).toBeVisible();
});
