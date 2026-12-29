import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { loginDev } from "./helpers";

// Règles WCAG 2.1 A et AA (contrastes, ARIA, libellés…), dans les deux thèmes :
// une couleur trop pâle ou un attribut ARIA invalide fait échouer la CI.
const PAGES = [
  "/",
  "/cours",
  "/cours/docker-dca",
  "/cours/docker-dca/13-multi-stage-build",
  "/cours/docker-dca/examen",
  "/glossaire",
  "/veille",
  "/blog",
  "/blog/nginx-504-conteneur-recree",
  "/missions",
  "/cours/mission-noteo",
  "/cours/mission-noteo/05-bascule",
  "/cours/mission-lumio",
  "/cours/mission-lumio/03-incident",
  "/a-propos",
  "/commencer",
  "/connexion",
];

async function violations(page: import("@playwright/test").Page) {
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  return results.violations.map((v) => `${v.id} (${v.nodes.length}) : ${v.nodes[0].target.join(" ")}`);
}

for (const theme of ["sombre", "clair"] as const) {
  test(`accessibilité : pages publiques, thème ${theme}`, async ({ page }) => {
    test.slow(); // dix pages analysées une par une
    if (theme === "clair") await page.addInitScript(() => localStorage.setItem("pipeline:theme", "light"));
    const found: string[] = [];
    for (const path of PAGES) {
      await page.goto(path);
      await expect(page.locator("h1").first()).toBeVisible();
      found.push(...(await violations(page)).map((v) => `${path} → ${v}`));
    }
    expect(found).toEqual([]);
  });
}

test("accessibilité : pages d'un élève connecté", async ({ page }) => {
  await loginDev(page, "/profil");
  const found: string[] = [];
  const onglets = ["cours", "certificats", "examens", "compte"].map((o) => `/profil?onglet=${o}`);
  for (const path of ["/profil", ...onglets, "/revision"]) {
    await page.goto(path);
    await expect(page.locator("h1").first()).toBeVisible();
    found.push(...(await violations(page)).map((v) => `${path} → ${v}`));
  }
  expect(found).toEqual([]);
});
