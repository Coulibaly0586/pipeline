import { expect, test } from "@playwright/test";

test("l'accueil mène à la page des cours, puis au cours Docker", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("h1")).toBeVisible();
  // Les cours ne sont plus listés sur l'accueil : ils ont leur page
  await expect(page.locator('main a[href="/cours/docker-dca"]')).toHaveCount(0);
  await page.locator("header").getByRole("link", { name: "Cours", exact: true }).click();
  await expect(page).toHaveURL(/\/cours$/);
  await expect(page.locator("h1")).toHaveText("Les cours");
  await page.locator('a[href="/cours/docker-dca"]').first().click();
  // Rendu serveur de la page du cours : plus lent quand toute la suite tourne en parallèle
  await expect(page).toHaveURL(/\/cours\/docker-dca$/, { timeout: 15_000 });
  await expect(page.locator("h1")).toContainText("Docker");
});

test("la page du cours liste les 8 modules et les 38 chapitres, projet final compris", async ({ page }) => {
  await page.goto("/cours/docker-dca");
  await expect(page.getByText("Docker Compose", { exact: false }).first()).toBeVisible();
  const chapters = page.locator('a[href^="/cours/docker-dca/"]');
  const hrefs = new Set(await chapters.evaluateAll((links) => links.map((a) => a.getAttribute("href")?.split("#")[0])));
  expect(hrefs.size).toBeGreaterThanOrEqual(38);
  expect(hrefs).toContain("/cours/docker-dca/36-commandes-compose");
  expect(hrefs).toContain("/cours/docker-dca/37-projet-final");
  await expect(page.getByText("Projet final", { exact: true }).first()).toBeVisible();
});

test("un chapitre affiche la théorie, les étapes et le quiz", async ({ page }) => {
  await page.goto("/cours/docker-dca/34-depends-on-healthchecks");
  await expect(page.locator("h1")).toContainText("healthchecks");
  await expect(page.getByText("pg_isready").first()).toBeVisible();
  await expect(page.locator("#quiz")).toBeAttached();
  await expect(page.getByRole("button", { name: "Commencer le quiz" })).toBeVisible();
});

test("un chapitre inconnu renvoie une page 404", async ({ page }) => {
  const response = await page.goto("/cours/docker-dca/99-nexiste-pas");
  expect(response?.status()).toBe(404);
});

test("la recherche (Ctrl+K) trouve un chapitre", async ({ page }) => {
  await page.goto("/");
  const dialog = page.locator("dialog.search-dialog");
  // Le raccourci n'écoute qu'une fois la page hydratée : on réessaie jusque-là
  await expect(async () => {
    await page.keyboard.press("Control+k");
    await expect(dialog).toBeVisible({ timeout: 1000 });
  }).toPass({ timeout: 15_000 });
  await dialog.locator('input[type="search"]').fill("healthcheck");
  // Le premier résultat (sélectionné) est le chapitre 34 ; Entrée l'ouvre
  const first = dialog.getByRole("option").first();
  await expect(first).toContainText("Ch. 34");
  await expect(first).toHaveAttribute("aria-selected", "true");
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/34-depends-on-healthchecks/);
});

test("le glossaire contient les termes du cours", async ({ page }) => {
  await page.goto("/glossaire");
  await expect(page.getByText("Docker Compose").first()).toBeVisible();
  await expect(page.getByText("healthcheck").first()).toBeVisible();
});

test("le thème se change et se retrouve après rechargement", async ({ page }) => {
  await page.goto("/");
  const toggle = page.getByRole("button", { name: /Thème :/ }).first();
  await toggle.click(); // sombre (par défaut) -> clair
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.getByRole("button", { name: /Thème : clair/ }).first()).toBeVisible();
});

test("les étapes restent dans leur colonne, sans passer sous le sommaire (écran portable)", async ({ page }) => {
  // Une longue ligne de terminal (l'alias du chapitre 27) élargissait toute la carte
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/cours/docker-dca/27-stockage-block-object");
  const overflow = await page.evaluate(() => {
    const main = document.querySelector(".chapter-main")!.getBoundingClientRect();
    const aside = document.querySelector(".chapter-aside")!.getBoundingClientRect();
    const cards = [...document.querySelectorAll(".chapter-main li.step")].map((li) => li.getBoundingClientRect().right);
    return { worst: Math.max(...cards) - main.right, gap: aside.left - Math.max(...cards) };
  });
  expect(overflow.worst).toBeLessThanOrEqual(1);
  expect(overflow.gap).toBeGreaterThan(0); // la carte s'arrête avant le sommaire
});

test("« Ouvrir dans Codespaces » seulement sur les cours qui y fonctionnent", async ({ page }) => {
  await page.goto("/cours/kubernetes-cka");
  const button = page.locator(".hero-actions").getByRole("link", { name: "Ouvrir dans Codespaces" });
  await expect(button).toHaveAttribute("href", /^https:\/\/codespaces\.new\/.+quickstart=1/);
  await expect(button).toHaveAttribute("href", /devcontainer_path=\.devcontainer%2Flab%2Fdevcontainer\.json/);
  await expect(page.locator(".sidebar-codespaces")).toContainText("4 cœurs"); // codespaces_note du cours

  // Docker (configuration du démon) et Linux (systemd) demandent une vraie VM
  for (const course of ["docker-dca", "linux-essentiels"]) {
    await page.goto(`/cours/${course}`);
    await expect(page.locator("h1")).toBeVisible();
    await expect(page.getByRole("link", { name: "Ouvrir dans Codespaces" })).toHaveCount(0);
  }
});

test("les anciens liens « /?niveau=… » mènent à la page des cours filtrée", async ({ page }) => {
  await page.goto("/?niveau=avanc%C3%A9");
  await expect(page).toHaveURL(/\/cours\?niveau=/);
  await expect(page.locator(".level-chips .chip.is-active")).toContainText("Avancé");
});

test("les cours sont rangés par domaine, et chacun n'apparaît qu'une fois", async ({ page }) => {
  await page.goto("/cours");
  await expect(page.locator(".course-domain h2")).toHaveText(["DevOps", "Data & IA", "Cybersécurité"]);
  const hrefs = await page.locator(".course-domain .course-card").evaluateAll((l) => l.map((a) => a.getAttribute("href")));
  expect(new Set(hrefs).size).toBe(hrefs.length);
  await expect(page.locator("#devops .course-card[href='/cours/docker-dca']")).toBeVisible();
  await expect(page.locator("#data-ia .course-card[href='/cours/mlops']")).toBeVisible();
  await expect(page.locator("#cybersecurite .course-card[href='/cours/cyber-fondamentaux']")).toBeVisible();

  await page.getByRole("navigation", { name: "Cours par domaine" }).getByRole("link", { name: /Cybersécurité/ }).click();
  await expect(page).toHaveURL(/#cybersecurite$/);
  await expect(page.locator("#cybersecurite h2")).toBeInViewport();
});

test("le filtre par niveau garde les domaines, et masque ceux qui sont vides", async ({ page }) => {
  await page.goto("/cours?niveau=d%C3%A9butant");
  const tags = await page.locator(".course-domain .course-card .tag").allTextContents();
  expect(tags.length).toBeGreaterThan(0);
  expect(new Set(tags)).toEqual(new Set(["débutant"]));
  for (const section of await page.locator(".course-domain").all())
    expect(await section.locator(".course-card").count()).toBeGreaterThan(0);
});
