import { expect, test } from "@playwright/test";

test("les indices se révèlent un par un et restent affichés", async ({ page }) => {
  await page.goto("/cours/linux-essentiels/02-droits-proprietaires");
  const step = page.locator("li.step").filter({ has: page.locator(".hint-button") }).first();
  const button = step.locator(".hint-button");
  await expect(button).toHaveText(/^Bloqué \? Voir l'indice 1 sur \d+$/);
  await expect(step.locator(".hint")).toHaveCount(0); // rien n'est dévoilé d'avance

  await button.click();
  await expect(step.locator(".hint")).toHaveCount(1);
  await expect(step.locator(".hint").first()).toBeFocused();
  const total = Number((await step.locator(".hint-label").first().innerText()).split("/")[1]);
  if (total > 1) await expect(button).toHaveText(`Indice suivant (2/${total})`);

  // Les indices déjà vus restent affichés après un rechargement
  await page.reload();
  const again = page.locator("li.step").filter({ has: page.locator(".hint") }).first();
  await expect(again.locator(".hint")).toHaveCount(1);
});
