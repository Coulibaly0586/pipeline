import { expect, test } from "@playwright/test";
import { loginDev } from "./helpers";

test("une étape validée dans le terminal apparaît sur la page, sans recharger", async ({ page, context }) => {
  await loginDev(page, "/cours/docker-dca/13-multi-stage-build");
  await page.goto("/cours/docker-dca/13-multi-stage-build");
  const step = page.locator("#step-01-mode-standalone");
  await expect(step.getByRole("button", { name: "Marquer comme faite" })).toBeVisible();

  // Ce que fait `pipeline check docker-dca 13 1` depuis la VM de l'élève
  const session = (await context.cookies()).find((c) => c.name === "pipeline_session");
  expect(session).toBeDefined();
  const response = await page.request.post("/api/cli/verify", {
    headers: { Authorization: `Bearer ${session!.value}` },
    data: {
      course_id: "docker-dca",
      chapter_id: "13-multi-stage-build",
      step_id: "01-mode-standalone",
      results: [{ index: 0, exit_code: 0, stdout: "" }],
    },
  });
  expect((await response.json()).passed).toBe(true);

  // La page relit la progression toute seule (au plus 10 s) et l'annonce
  await expect(step.getByText("Validée par pipeline check")).toBeVisible({ timeout: 15_000 });
  await expect(page.getByRole("status").getByText("Étape validée depuis ton terminal")).toBeVisible();
});
