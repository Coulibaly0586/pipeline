import { expect, test } from "@playwright/test";

test("la page des cours propose de reprendre le dernier chapitre ouvert", async ({ page }) => {
  await page.goto("/cours");
  await expect(page.locator(".resume-banner")).toHaveCount(0); // premier passage : rien à reprendre

  await page.goto("/cours/linux-essentiels/03-pipes-filtres");
  await expect(page.locator("h1")).toBeVisible();
  await page.goto("/cours");
  const banner = page.locator(".resume-banner");
  await expect(banner).toContainText("Reprendre là où tu t'es arrêté");
  await expect(banner).toContainText("03 ·");
  await banner.click();
  await expect(page).toHaveURL(/\/cours\/linux-essentiels\/03-pipes-filtres$/);
});

test("le bouton du cours passe de « Commencer » à « Continuer »", async ({ page }) => {
  await page.goto("/cours/linux-essentiels");
  await expect(page.getByRole("link", { name: "Commencer le cours →" })).toBeVisible();
  await expect(page.locator(".module-label").first()).toHaveText("Module 1");

  await page.goto("/cours/linux-essentiels/01-shell-arborescence");
  await page.getByRole("button", { name: "Marquer comme faite" }).first().click();
  await page.goto("/cours/linux-essentiels");
  const next = page.getByRole("link", { name: "Continuer →" });
  await expect(next).toBeVisible();
  await expect(next).toHaveAttribute("href", "/cours/linux-essentiels/01-shell-arborescence");
});

test("la barre de lecture avance avec le défilement", async ({ page }) => {
  await page.goto("/cours/linux-essentiels/03-pipes-filtres");
  const bar = page.locator(".reading-progress-bar");
  await expect(bar).toHaveAttribute("style", /scaleX\(0\)/);
  await page.mouse.wheel(0, 3000);
  await expect(bar).not.toHaveAttribute("style", /scaleX\(0\)/);
});
