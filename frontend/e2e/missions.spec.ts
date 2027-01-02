import { expect, test } from "@playwright/test";

test("les mises en situation s'ouvrent depuis l'en-tête, à part des cours", async ({ page }) => {
  await page.goto("/");
  await page.locator("header").getByRole("link", { name: "Mises en situation", exact: true }).click();
  await expect(page).toHaveURL(/\/missions$/);
  await expect(page.locator("h1")).toHaveText("Mises en situation");
  await expect(page.locator(".mission-card")).toHaveCount(4);
  await expect(page.locator(".mission-card", { hasText: "Lumio" })).toContainText("astreinte");
  await expect(page.locator(".mission-card", { hasText: "Notéo" })).toContainText("Kubernetes");
  await expect(page.locator(".mission-card", { hasText: "Ardoise" })).toContainText("brûlé");
  await expect(page.locator(".mission-card", { hasText: "Sika" })).toContainText("fraude");
  // Une mission n'apparaît pas dans le catalogue des cours
  await page.goto("/cours");
  await expect(page.getByText("Notéo : migrer Mémo vers Kubernetes")).toHaveCount(0);
});

test("une mission : le brief, les jalons, et pas d'examen blanc", async ({ page }) => {
  await page.goto("/missions");
  await page.locator(".mission-card", { hasText: "Notéo" }).click();
  await expect(page).toHaveURL(/\/cours\/mission-noteo$/);
  await expect(page.getByRole("heading", { name: "La demande" })).toBeVisible();
  await expect(page.locator(".mission-mail")).toContainText("Camille Martin");
  await expect(page.getByRole("heading", { name: "Les contraintes" })).toBeVisible();
  await expect(page.locator(".mission-prerequis a")).toHaveCount(3);
  await expect(page.getByRole("link", { name: "Examen blanc" })).toHaveCount(0);
  await expect(page.locator(".breadcrumb")).toContainText("Mises en situation");
});

test("un jalon : la démarche, l'imprévu, et le débrief verrouillé", async ({ page }) => {
  await page.goto("/cours/mission-noteo/05-bascule");
  await expect(page.locator(".project-badge")).toContainText("Jalon 5");
  await expect(page.getByRole("heading", { name: "Comment on s'y prendrait en entreprise" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Les tâches" })).toBeVisible();
  await expect(page.locator(".step.is-imprevu .step-imprevu")).toHaveText(/Imprévu/);
  await expect(page.getByRole("heading", { name: "Le débrief" })).toBeVisible();
  await expect(page.locator(".corrige-verrouille")).toContainText("débrief");
});
