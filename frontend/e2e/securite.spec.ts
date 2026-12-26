import { expect, test, type Page } from "@playwright/test";
import { loginDev, startQuiz } from "./helpers";

// Relève chaque violation de la Content-Security-Policy (proxy.ts) : une page
// qui casse sous la CSP le signale ici, au lieu de casser en silence en production.
async function watchViolations(page: Page): Promise<string[]> {
  const violations: string[] = [];
  await page.exposeFunction("__cspViolation", (text: string) => violations.push(text));
  await page.addInitScript(() => {
    document.addEventListener("securitypolicyviolation", (event) => {
      (window as unknown as { __cspViolation: (t: string) => void }).__cspViolation(
        `${event.violatedDirective} ${event.blockedURI} (${location.pathname})`,
      );
    });
  });
  page.on("console", (message) => {
    if (message.type() === "error" && message.text().includes("Content Security Policy")) violations.push(message.text());
  });
  return violations;
}

test("CSP : un nonce neuf à chaque page, posé sur les scripts", async ({ page }) => {
  const first = await page.goto("/");
  const policy = first?.headers()["content-security-policy"] ?? "";
  expect(policy).toMatch(/script-src 'self' 'nonce-[A-Za-z0-9+/=]+' 'strict-dynamic'/);
  expect(policy).toContain("frame-ancestors 'none'");
  expect(policy).toContain("object-src 'none'");

  const nonce = policy.match(/'nonce-([^']+)'/)?.[1];
  // Le navigateur masque l'attribut nonce une fois lu : on lit la propriété
  const themeNonce = await page.locator("head script:not([src])").first().evaluate((s: HTMLScriptElement) => s.nonce);
  expect(themeNonce).toBe(nonce);

  const second = await page.goto("/");
  expect(second?.headers()["content-security-policy"]).not.toBe(policy);
});

test("CSP : aucune violation sur les pages principales", async ({ page }) => {
  const violations = await watchViolations(page);

  for (const path of ["/", "/cours/docker-dca", "/cours/docker-dca/13-multi-stage-build", "/glossaire", "/connexion"]) {
    await page.goto(path);
    await expect(page.locator("h1").first()).toBeVisible();
  }
  // Recherche et thème : du JavaScript qui doit fonctionner sous la CSP
  await page.goto("/");
  await page.getByRole("button", { name: /Rechercher/ }).first().click();
  await page.keyboard.type("docker");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");

  // Connecté : formulaire de connexion (form-action), profil, révision, quiz
  await loginDev(page, "/profil");
  await page.goto("/revision");
  await startQuiz(page, "13-multi-stage-build");

  expect(violations).toEqual([]);
});
