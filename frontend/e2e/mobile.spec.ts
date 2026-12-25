import { expect, test } from "@playwright/test";

test("le menu mobile s'ouvre, puis se referme après une navigation", async ({ page }) => {
  await page.goto("/");
  const button = page.getByRole("button", { name: "Ouvrir le menu" });
  await button.click();
  const panel = page.locator("#menu-mobile");
  await expect(panel).toBeVisible();
  await panel.getByRole("link", { name: "À propos" }).click();
  await expect(page).toHaveURL(/\/a-propos/);
  await expect(panel).toBeHidden();
});

test("le menu mobile se referme avec Échap", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Ouvrir le menu" }).click();
  await expect(page.locator("#menu-mobile")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator("#menu-mobile")).toBeHidden();
});

test("pas de défilement horizontal sur un chapitre", async ({ page }) => {
  await page.goto("/cours/docker-dca/33-compose-stack-nourri");
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
});
