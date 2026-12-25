import { expect, test } from "@playwright/test";
import { loginDev, startQuiz } from "./helpers";

test("sans compte, le quiz invite à se connecter", async ({ page }) => {
  await page.goto("/cours/docker-dca/32-compose-syntaxe#quiz");
  await expect(page.getByRole("link", { name: "Connecte-toi" })).toBeVisible();
  await page.getByLabel("J'ai compris, je suis prêt à commencer.").check();
  await expect(page.getByRole("button", { name: "Commencer le quiz" })).toBeDisabled();
});

test("la connexion de développement ouvre le profil", async ({ page }) => {
  const login = await loginDev(page);
  await expect(page).toHaveURL(/\/profil/);
  await expect(page.locator("h1")).toContainText(login);
});

test("mode examen : quitter la fenêtre annule la tentative avec 0", async ({ page }) => {
  await loginDev(page, "/cours/docker-dca/32-compose-syntaxe");
  await startQuiz(page, "32-compose-syntaxe");
  // Ce que fait le navigateur quand on clique dans une autre application
  await page.evaluate(() => window.dispatchEvent(new Event("blur")));
  await expect(page.getByText("Tentative annulée.")).toBeVisible();
  await expect(page.locator(".score-value")).toContainText("0");
});

test("mode examen : changer d'onglet annule aussi la tentative", async ({ page }) => {
  await loginDev(page, "/cours/docker-dca/33-compose-stack-nourri");
  await startQuiz(page, "33-compose-stack-nourri");
  await page.evaluate(() => {
    Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true });
    document.dispatchEvent(new Event("visibilitychange"));
  });
  await expect(page.getByText("Tentative annulée.")).toBeVisible();
});

test("un quiz terminé affiche un score et consomme une tentative", async ({ page }) => {
  await loginDev(page, "/cours/docker-dca/35-variables-env");
  await page.goto("/cours/docker-dca/35-variables-env#quiz");
  await expect(page.getByText("Tentatives restantes sur 24 h")).toContainText("3/3");

  await startQuiz(page, "35-variables-env");
  // Répondre à chaque question (le premier choix) : le score importe peu ici
  for (const question of await page.locator(".quiz-run fieldset").all()) {
    await question.locator("input").first().check();
  }
  await page.getByRole("button", { name: "Valider mes réponses" }).click();
  await expect(page.locator(".score-value")).toContainText("/20");

  await page.reload();
  await expect(page.getByText("Tentatives restantes sur 24 h")).toContainText("2/3");
});
