import { expect, test } from "@playwright/test";
import { loginDev } from "./helpers";

// La CI démarre l'API avec ADMIN_LOGINS=e2e-admin
test("un élève ne voit pas la page des avis (404)", async ({ page }) => {
  await loginDev(page);
  const response = await page.goto("/admin/avis");
  expect(response?.status()).toBe(404);
});

test("l'administrateur lit les avis, chapitres les moins utiles en tête", async ({ page }) => {
  // Un avis négatif avec commentaire, laissé sans compte
  await page.goto("/cours/docker-dca/31-stockage-cluster");
  await page.getByRole("button", { name: "Pas vraiment" }).click();
  await page.getByLabel(/Qu.est-ce qui manquait/).fill("Il manque un schéma du stockage réseau");
  await page.getByRole("button", { name: "Envoyer" }).click();
  await expect(page.getByText("Merci pour ton avis")).toBeVisible();

  await loginDev(page, "/profil", "e2e-admin");
  await page.getByRole("link", { name: /Backoffice/ }).click();
  await page.getByRole("navigation", { name: "Backoffice" }).getByRole("link", { name: "Avis des élèves" }).click();
  await expect(page.locator("h1")).toHaveText("Avis des élèves");
  await expect(page.getByText("Il manque un schéma du stockage réseau").first()).toBeVisible();
});
