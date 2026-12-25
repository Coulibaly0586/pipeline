import { expect, type Page } from "@playwright/test";

/** Connexion de développement (AUTH_DEV_LOGIN) avec un compte neuf à chaque test. */
export async function loginDev(page: Page, next = "/profil", fixed?: string): Promise<string> {
  const login = fixed ?? `e2e-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
  await page.goto(`/connexion?next=${encodeURIComponent(next)}`);
  await page.locator('input[name="login"]').fill(login);
  await page.locator("form.dev-login button[type=submit]").click();
  await page.waitForURL((url) => !url.pathname.startsWith("/connexion") && !url.pathname.startsWith("/auth"));
  return login;
}

/** Ouvre le quiz d'un chapitre et le lance (case à cocher + bouton). */
export async function startQuiz(page: Page, chapter: string) {
  await page.goto(`/cours/docker-dca/${chapter}#quiz`);
  await page.getByLabel("J'ai compris, je suis prêt à commencer.").check();
  await page.getByRole("button", { name: "Commencer le quiz" }).click();
  await expect(page.locator(".quiz-run fieldset").first()).toBeEnabled();
}
