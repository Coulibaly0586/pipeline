import { expect, test, type Page } from "@playwright/test";
import { loginDev } from "./helpers";

async function startExam(page: Page) {
  await page.goto("/cours/docker-dca/examen");
  await expect(page.getByText("Entraînement")).toBeVisible(); // format par défaut
  await page.getByLabel("J'ai compris, je suis prêt à commencer.").check();
  await page.getByRole("button", { name: "Commencer l'examen" }).click();
  await expect(page.locator(".quiz-run fieldset")).toHaveCount(20);
  await expect(page.locator(".quiz-run fieldset").first()).toBeEnabled();
}

test("sans compte, l'examen blanc invite à se connecter", async ({ page }) => {
  await page.goto("/cours/docker-dca/examen");
  await expect(page.locator("h1")).toHaveText("Examen blanc");
  await expect(page.getByText("Examen complet")).toBeVisible();
  await expect(page.getByRole("link", { name: "Connecte-toi" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Commencer l'examen" })).toBeDisabled();
});

test("examen blanc : score par module, corrections, puis révision des erreurs", async ({ page }) => {
  // Le scénario le plus long de la suite (20 questions, puis la révision) : 30 s ne suffisent pas toujours en parallèle
  test.slow();
  await loginDev(page, "/cours/docker-dca/examen");
  await startExam(page);
  await expect(page.locator(".exam-timer")).toContainText(/2\d:\d\d|30:00/);

  // Répondre au premier choix partout : des erreurs sont quasi certaines
  for (const question of await page.locator(".quiz-run fieldset").all()) {
    await question.locator("input").first().check();
  }
  await page.getByRole("button", { name: "Terminer l'examen" }).click();
  await expect(page.locator(".exam-result .score-value")).toContainText("%");
  await expect(page.getByRole("heading", { name: "Par module" })).toBeVisible();

  // L'historique est à jour, et les erreurs attendent sur la page Révision
  await page.reload();
  await expect(page.getByRole("heading", { name: "Tes derniers examens" })).toBeVisible();
  await expect(page.getByText("Examens restants sur 24 h")).toContainText("1/2");

  // L'en-tête signale les questions à revoir aujourd'hui
  await expect(page.locator(".main-nav .nav-count")).toHaveText(/^\d+$/);
  await page.locator(".main-nav").getByRole("link", { name: /Révision/ }).click();
  await expect(page).toHaveURL(/\/revision$/);
  // Les intervalles viennent de l'API (app/spaced.py) : une seule source de vérité
  await expect(page.locator(".lead")).toContainText("1 jour, 3 jours, 7 jours puis 21 jours");
  const card = page.locator(".revision-card").first();
  await expect(card).toBeVisible();
  await card.locator("input").first().check();
  await card.getByRole("button", { name: "Vérifier" }).click();
  await expect(card.getByRole("status")).toContainText(/Juste|Pas encore/);

  // Révision espacée : après la correction, la bonne réponse programme un rappel pour demain
  if ((await card.getByRole("status").innerText()).includes("Pas encore")) {
    // Les choix surlignés disparaissent dès qu'on change de réponse : les relever d'abord
    const labels = card.locator("label.choice");
    const expected = await labels.evaluateAll((all) =>
      all.flatMap((label, i) => (label.classList.contains("is-expected") ? [i] : [])),
    );
    for (let i = 0; i < (await labels.count()); i++) {
      const input = labels.nth(i).locator("input");
      if ((await input.isChecked()) !== expected.includes(i)) await input.click();
    }
    await card.getByRole("button", { name: "Vérifier" }).click();
  }
  await expect(card.getByRole("status")).toContainText("Elle reviendra demain");
  await page.reload();
  await expect(page.locator(".revision-summary")).toContainText("1 programmée");
});

test("examen blanc : quitter la fenêtre annule l'examen", async ({ page }) => {
  await loginDev(page, "/cours/docker-dca/examen");
  await startExam(page);
  await page.evaluate(() => window.dispatchEvent(new Event("blur")));
  await expect(page.getByText("Examen annulé.")).toBeVisible();
});

test("la page Révision demande un compte, puis est vide pour un nouvel élève", async ({ page }) => {
  await page.goto("/revision");
  await expect(page.getByRole("link", { name: "Connecte-toi" })).toBeVisible();
  await loginDev(page, "/revision");
  await expect(page.getByText("Rien à revoir pour l'instant")).toBeVisible();
});
