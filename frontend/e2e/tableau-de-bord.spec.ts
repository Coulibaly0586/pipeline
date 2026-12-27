import { expect, test } from "@playwright/test";
import { loginDev } from "./helpers";

test("le profil range le tableau de bord, les certificats et le compte dans des onglets", async ({ page }) => {
  await loginDev(page);
  const dashboard = page.locator(".dashboard");
  await expect(dashboard.getByRole("heading", { name: "Tableau de bord" })).toBeVisible();
  await expect(dashboard).toContainText("Série en cours");
  await expect(dashboard.getByRole("img", { name: /jour.* d'activité sur les 12 dernières semaines/ })).toBeVisible();
  await expect(page.locator(".next-up")).toContainText("Pour commencer");
  const onglets = page.getByRole("navigation", { name: "Sections du profil" });
  await expect(onglets.getByRole("link", { name: "Aperçu" })).toHaveAttribute("aria-current", "page");

  await onglets.getByRole("link", { name: /Certificats et badges/ }).click();
  await expect(page).toHaveURL(/onglet=certificats/);
  const certificates = page.locator(".certificates");
  await expect(certificates.getByRole("heading", { name: "Certificats" })).toBeVisible();
  await expect(certificates.locator("li").first()).toContainText("chapitres validés");
  await expect(certificates.getByRole("button", { name: "Obtenir mon certificat" })).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Badges de compétences" })).toBeVisible();

  await onglets.getByRole("link", { name: "Compte" }).click();
  await expect(page.getByRole("heading", { name: "Valider tes étapes avec la CLI" })).toBeVisible();
});

test("un certificat inconnu donne une page introuvable", async ({ page }) => {
  const response = await page.goto("/certificat/00000000-0000-4000-8000-000000000000");
  expect(response?.status()).toBe(404);
});

test("le mode focus masque l'en-tête et le sommaire, Échap le quitte", async ({ page }) => {
  await page.goto("/cours/linux-essentiels/02-droits-proprietaires");
  await page.getByRole("button", { name: "Mode focus" }).click();
  await expect(page.locator(".site-header")).toBeHidden();
  await expect(page.locator(".chapter-aside")).toBeHidden();

  // Retenu d'un chapitre à l'autre
  await page.goto("/cours/linux-essentiels/03-pipes-filtres");
  await expect(page.getByRole("button", { name: "Quitter le mode focus" })).toBeVisible();
  await expect(page.locator(".site-header")).toBeHidden();

  await page.keyboard.press("Escape");
  await expect(page.locator(".site-header")).toBeVisible();
  await expect(page.getByRole("button", { name: "Mode focus" })).toHaveAttribute("aria-pressed", "false");
});
