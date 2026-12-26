import { expect, test } from "@playwright/test";
import { loginDev } from "./helpers";

// La CI démarre l'API avec ADMIN_LOGINS=e2e-admin

test("le backoffice n'existe pas pour un élève", async ({ page }) => {
  await loginDev(page);
  for (const path of ["/admin", "/admin/contenu", "/admin/utilisateurs"]) {
    expect((await page.goto(path))?.status()).toBe(404);
  }
});

test("l'admin nomme un éditeur, qui n'accède qu'au contenu", async ({ browser }) => {
  test.setTimeout(90_000); // deux comptes, plusieurs pages : plus long qu'un test ordinaire
  const editorPage = await browser.newPage();
  const editor = await loginDev(editorPage);

  const admin = await browser.newPage();
  await loginDev(admin, "/admin", "e2e-admin");
  await expect(admin.getByRole("heading", { name: "Vue d'ensemble" })).toBeVisible();
  await admin.goto(`/admin/utilisateurs?q=${editor}`);
  await admin.getByRole("link", { name: `@${editor}` }).click();
  // Réessaie tant que la page n'est pas hydratée (le choix serait sinon remis à zéro)
  const save = admin.getByRole("button", { name: "Enregistrer le rôle" });
  await expect(async () => {
    await admin.getByLabel("Rôle").selectOption("editeur");
    await expect(save).toBeEnabled({ timeout: 1_000 });
  }).toPass();
  await save.click();
  await expect(admin.getByText("Rôle mis à jour.")).toBeVisible();

  await admin.goto("/admin/journal?action=user");
  await expect(admin.locator("tbody")).toContainText(editor);

  // /admin redirige un éditeur vers le contenu (pas de vue d'ensemble pour lui)
  const home = await editorPage.request.get("/admin", { maxRedirects: 0 });
  expect(home.headers()["location"] ?? "").toContain("/admin/contenu");
  // Après la connexion, la progression se synchronise et peut interrompre une navigation
  await expect(async () => {
    await editorPage.goto("/admin/contenu");
  }).toPass();
  const nav = editorPage.getByRole("navigation", { name: "Backoffice" });
  await expect(nav.getByRole("link", { name: "Contenu des cours" })).toBeVisible();
  await expect(nav.getByRole("link", { name: "Utilisateurs et rôles" })).toHaveCount(0);
  expect((await editorPage.goto("/admin/utilisateurs"))?.status()).toBe(404);
});

test("l'éditeur de contenu valide en direct et refuse un fichier cassé", async ({ page }) => {
  await loginDev(page, "/admin/contenu", "e2e-admin");
  await page.evaluate(() => localStorage.removeItem("pipeline:backoffice:panier:v1"));
  const linux = page.locator("details.tree-course", { hasText: "Linux pour le DevOps" });
  await linux.locator("summary", { hasText: "Linux pour le DevOps" }).click();
  await linux.locator("summary", { hasText: /^01 · / }).click();
  await linux.getByRole("button", { name: "chapter.yaml" }).first().click();
  const editor = page.getByRole("textbox", { name: /Contenu de linux-essentiels/ });
  await expect(editor).toHaveValue(/title:/);

  await editor.fill("title: Sans numéro\n");
  await expect(page.locator(".content-validation.is-ko")).toContainText("chapter.yaml", { timeout: 20_000 });
  await expect(page.getByRole("button", { name: "Proposer (pull request)" })).toBeDisabled();

  await page.getByRole("button", { name: "Annuler les modifications" }).click();
  await expect(page.locator(".content-basket")).toContainText("Aucune modification en attente.");
});

test("l'analyse pédagogique affiche l'entonnoir et filtre par cours et période", async ({ page }) => {
  await loginDev(page, "/admin/analyse", "e2e-admin");
  await expect(page.getByRole("heading", { name: "Analyse pédagogique" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Parcours chapitre par chapitre" })).toBeVisible();
  await expect(page.locator(".funnel li").first()).toContainText("01");

  await page.getByRole("navigation", { name: "Cours analysé" }).getByRole("link", { name: /^Kubernetes/ }).click();
  await expect(page).toHaveURL(/cours=kubernetes-cka/);
  await expect(page.locator(".funnel")).toContainText("Architecture d'un cluster");
  await page.getByRole("navigation", { name: "Période analysée" }).getByRole("link", { name: "30 jours" }).click();
  await expect(page).toHaveURL(/jours=30/);
  await expect(page.getByRole("heading", { name: "Étapes qui bloquent" })).toBeVisible();
});
