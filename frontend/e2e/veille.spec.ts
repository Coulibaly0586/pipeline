import { expect, test } from "@playwright/test";

test("la page Veille s'ouvre depuis l'en-tête et filtre par thème", async ({ page }) => {
  await page.goto("/");
  await page.locator("header").getByRole("link", { name: "Veille", exact: true }).click();
  await expect(page).toHaveURL(/\/veille$/);
  await expect(page.locator("h1")).toHaveText("La veille DevOps");
  await expect(page.getByRole("link", { name: "Tout" })).toHaveAttribute("aria-current", "page");

  // Avec ou sans articles (la collecte dépend d'Internet), la page reste utilisable
  const chips = page.locator(".news-filters .chip").filter({ hasNotText: "Tout" });
  if ((await chips.count()) > 0) {
    const first = chips.first();
    const theme = (await first.textContent())!.replace(/\d+/g, "").trim();
    await first.click();
    await expect(page).toHaveURL(/theme=/);
    await expect(page.locator(".news-filters .chip.is-active")).toContainText(theme);
    for (const tags of await page.locator(".news-item .news-tags").all()) {
      await expect(tags).toContainText(theme);
    }
  }
});

test("les liens d'articles s'ouvrent dans un nouvel onglet, sans transmettre la page d'origine", async ({ page }) => {
  await page.goto("/veille");
  for (const link of (await page.locator(".news-item h3 a").all()).slice(0, 5)) {
    await expect(link).toHaveAttribute("target", "_blank");
    await expect(link).toHaveAttribute("rel", /noopener/);
    await expect(link).toHaveAttribute("href", /^https?:\/\//);
  }
});

test("l'ancienne adresse /informations mène à la veille", async ({ page }) => {
  await page.goto("/informations");
  await expect(page).toHaveURL(/\/veille$/);
  await expect(page.locator("h1")).toHaveText("La veille DevOps");
});
