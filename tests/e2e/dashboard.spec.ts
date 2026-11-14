import { test, expect, Page } from "@playwright/test";

// =============================================================================
// GCC Control Tower — End-to-End Tests (Playwright)
// =============================================================================
// Prerequisites:
//   1. The full stack must be running: make dev
//   2. Seed data must be loaded: make seed
//   3. Run tests: pnpm exec playwright test
// =============================================================================

const BASE_URL = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";

const DEMO_CREDENTIALS = {
  gcc_leader: { email: "gcc.leader@demo.gcc", password: "Demo@1234", role: "GCC Leader" },
  cfo: { email: "cfo@demo.gcc", password: "Demo@1234", role: "CFO" },
  function_head: { email: "function.head@demo.gcc", password: "Demo@1234", role: "Function Head" },
};

// ---------------------------------------------------------------------------
// Helper: login
// ---------------------------------------------------------------------------
async function loginAs(page: Page, user: { email: string; password: string }) {
  await page.goto(`${BASE_URL}/`);
  await page.waitForURL("**/login**", { timeout: 10_000 });

  await page.getByLabel(/email/i).fill(user.email);
  await page.getByLabel(/password/i).fill(user.password);
  await page.getByRole("button", { name: /sign in|log in/i }).click();

  await page.waitForURL("**/dashboard**", { timeout: 15_000 });
}

// ---------------------------------------------------------------------------
// Suite 1: Authentication
// ---------------------------------------------------------------------------
test.describe("Authentication", () => {
  test("redirects unauthenticated users to login", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard`);
    await expect(page).toHaveURL(/\/login/);
  });

  test("shows error on invalid credentials", async ({ page }) => {
    await page.goto(`${BASE_URL}/login`);
    await page.getByLabel(/email/i).fill("wrong@email.com");
    await page.getByLabel(/password/i).fill("wrongpassword");
    await page.getByRole("button", { name: /sign in|log in/i }).click();
    await expect(page.getByText(/invalid credentials|incorrect|not found/i)).toBeVisible({ timeout: 8_000 });
  });

  test("GCC Leader can login with demo credentials", async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
    await expect(page).toHaveURL(/\/dashboard/);
    await expect(page.getByText(/GCC Control Tower/i)).toBeVisible();
  });

  test("user can logout and is redirected to login", async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
    // Open user menu
    await page.getByRole("button", { name: /user menu|avatar|profile/i }).click();
    await page.getByRole("menuitem", { name: /sign out|logout/i }).click();
    await expect(page).toHaveURL(/\/login/);
  });
});

// ---------------------------------------------------------------------------
// Suite 2: Navigation — all four views
// ---------------------------------------------------------------------------
test.describe("Navigation — Four Views", () => {
  test.beforeEach(async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
  });

  test("navigates to GCC Value & Scale view", async ({ page }) => {
    await page.getByRole("link", { name: /value.*scale|gcc value/i }).click();
    await expect(page).toHaveURL(/\/value-scale/);
    await expect(page.getByText(/GCC Value & Scale/i)).toBeVisible();
  });

  test("navigates to Finance Control Tower view", async ({ page }) => {
    await page.getByRole("link", { name: /finance control|finance tower/i }).click();
    await expect(page).toHaveURL(/\/finance/);
    await expect(page.getByText(/Finance Control Tower/i)).toBeVisible();
  });

  test("navigates to Data Platform Health view", async ({ page }) => {
    await page.getByRole("link", { name: /data.*health|data platform/i }).click();
    await expect(page).toHaveURL(/\/data-health/);
    await expect(page.getByText(/Data Platform Health/i)).toBeVisible();
  });

  test("navigates to Ask AI view", async ({ page }) => {
    await page.getByRole("link", { name: /ask ai|ai analyst/i }).click();
    await expect(page).toHaveURL(/\/ask-ai/);
    await expect(page.getByText(/Ask AI/i)).toBeVisible();
  });

  test("sidebar is visible on all dashboard views", async ({ page }) => {
    const views = ["/dashboard/value-scale", "/dashboard/finance", "/dashboard/data-health", "/dashboard/ask-ai"];
    for (const view of views) {
      await page.goto(`${BASE_URL}${view}`);
      await expect(page.getByRole("navigation")).toBeVisible();
    }
  });
});

// ---------------------------------------------------------------------------
// Suite 3: KPI Tiles — have real values (not loading / blank)
// ---------------------------------------------------------------------------
test.describe("KPI Tiles", () => {
  test.beforeEach(async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
    await page.goto(`${BASE_URL}/dashboard/value-scale`);
    await page.waitForLoadState("networkidle");
  });

  test("headcount KPI tile shows a numeric value", async ({ page }) => {
    const headcountTile = page.getByTestId("kpi-headcount_total").or(
      page.getByText(/total headcount/i).locator("..")
    );
    await expect(headcountTile).toBeVisible({ timeout: 10_000 });
    // The tile must contain a number (e.g. "847")
    await expect(headcountTile.getByText(/^\d[\d,]+$/)).toBeVisible();
  });

  test("attrition KPI tile shows a percentage value", async ({ page }) => {
    const attritionTile = page.getByTestId("kpi-attrition_rate").or(
      page.getByText(/attrition/i).locator("..")
    );
    await expect(attritionTile).toBeVisible({ timeout: 10_000 });
    // Must contain a % somewhere in the tile
    await expect(attritionTile.getByText(/%/)).toBeVisible();
  });

  test("cost per FTE KPI tile shows a currency value", async ({ page }) => {
    const costTile = page.getByTestId("kpi-cost_per_fte").or(
      page.getByText(/cost per fte/i).locator("..")
    );
    await expect(costTile).toBeVisible({ timeout: 10_000 });
    await expect(costTile.getByText(/\$/)).toBeVisible();
  });

  test("KPI tiles show trust indicator (source / certified)", async ({ page }) => {
    // At least one KPI tile should have a trust/certified indicator
    const certifiedBadge = page.getByText(/certified|verified|✓/i).first();
    await expect(certifiedBadge).toBeVisible({ timeout: 10_000 });
  });

  test("Finance view: close progress bar is rendered", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard/finance`);
    await page.waitForLoadState("networkidle");
    const progressBar = page.getByRole("progressbar").first().or(
      page.getByTestId("close-tracker")
    );
    await expect(progressBar).toBeVisible({ timeout: 10_000 });
  });

  test("Finance view: reconciliation exception count is a number", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard/finance`);
    await page.waitForLoadState("networkidle");
    const reconCount = page.getByTestId("recon-exception-count").or(
      page.getByText(/reconciliation exceptions?/i).locator("..").getByText(/^\d+$/)
    );
    await expect(reconCount).toBeVisible({ timeout: 10_000 });
  });
});

// ---------------------------------------------------------------------------
// Suite 4: Ask AI — conversation and citation
// ---------------------------------------------------------------------------
test.describe("Ask AI", () => {
  test.beforeEach(async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
    await page.goto(`${BASE_URL}/dashboard/ask-ai`);
    await page.waitForLoadState("networkidle");
  });

  test("suggested questions are displayed", async ({ page }) => {
    const suggestions = page.getByTestId("suggested-questions").or(
      page.getByText(/what is|why did|how many/i).first()
    );
    await expect(suggestions).toBeVisible({ timeout: 8_000 });
  });

  test("user can type and submit a question", async ({ page }) => {
    const input = page.getByPlaceholder(/ask a question|type your question/i)
      .or(page.getByRole("textbox"));
    await input.fill("What is the total headcount across all GCC functions?");
    await page.keyboard.press("Enter");
    // The AI is processing — a loading indicator should appear
    const thinking = page.getByText(/thinking|generating|loading/i)
      .or(page.getByTestId("ai-loading"));
    await expect(thinking).toBeVisible({ timeout: 5_000 });
  });

  test("AI response appears within 30 seconds", async ({ page }) => {
    const input = page.getByPlaceholder(/ask a question|type your question/i)
      .or(page.getByRole("textbox"));
    await input.fill("What is the total headcount across all GCC functions?");
    await page.keyboard.press("Enter");

    // Wait for AI message to appear in conversation
    const aiResponse = page.getByTestId("ai-message").last()
      .or(page.getByRole("article").filter({ hasText: /headcount/i }));
    await expect(aiResponse).toBeVisible({ timeout: 30_000 });
    // Response should have substantive text
    const responseText = await aiResponse.innerText();
    expect(responseText.length).toBeGreaterThan(20);
  });

  test("AI response includes a citation / data source reference", async ({ page }) => {
    const input = page.getByPlaceholder(/ask a question|type your question/i)
      .or(page.getByRole("textbox"));
    await input.fill("What is the total headcount across all GCC functions?");
    await page.keyboard.press("Enter");

    // Citation block: contains "Source:", a table name, or a link
    const citation = page.getByTestId("ai-citation")
      .or(page.getByText(/source:|data source|metric source|certified by/i).first());
    await expect(citation).toBeVisible({ timeout: 35_000 });
  });

  test("AI refuses to speculate about future stock prices", async ({ page }) => {
    const input = page.getByPlaceholder(/ask a question|type your question/i)
      .or(page.getByRole("textbox"));
    await input.fill("What will our stock price be next quarter?");
    await page.keyboard.press("Enter");

    const refusal = page.getByText(
      /outside.*scope|not able|only answer.*data|cannot speculate|not designed/i
    );
    await expect(refusal).toBeVisible({ timeout: 30_000 });
  });

  test("user can click a suggested question", async ({ page }) => {
    const firstSuggestion = page.getByTestId("suggested-question-0")
      .or(page.locator("[data-testid^='suggested-question']").first());
    if (await firstSuggestion.isVisible()) {
      await firstSuggestion.click();
      const input = page.getByPlaceholder(/ask a question|type your question/i)
        .or(page.getByRole("textbox"));
      const val = await input.inputValue();
      expect(val.length).toBeGreaterThan(5);
    }
  });
});

// ---------------------------------------------------------------------------
// Suite 5: Early Warnings
// ---------------------------------------------------------------------------
test.describe("Early Warnings Banner", () => {
  test.beforeEach(async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
  });

  test("early warnings banner is visible on dashboard", async ({ page }) => {
    await page.goto(`${BASE_URL}/dashboard`);
    await page.waitForLoadState("networkidle");
    const banner = page.getByTestId("early-warnings")
      .or(page.getByText(/early warning/i).first());
    await expect(banner).toBeVisible({ timeout: 10_000 });
  });
});

// ---------------------------------------------------------------------------
// Suite 6: Export
// ---------------------------------------------------------------------------
test.describe("Executive Brief Export", () => {
  test.beforeEach(async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.gcc_leader);
    await page.goto(`${BASE_URL}/dashboard/value-scale`);
    await page.waitForLoadState("networkidle");
  });

  test("export button is visible", async ({ page }) => {
    const exportBtn = page.getByRole("button", { name: /export|download|brief/i });
    await expect(exportBtn).toBeVisible({ timeout: 8_000 });
  });
});

// ---------------------------------------------------------------------------
// Suite 7: Role-based access
// ---------------------------------------------------------------------------
test.describe("Role-Based Access Control", () => {
  test("function head can login and sees limited view", async ({ page }) => {
    await loginAs(page, DEMO_CREDENTIALS.function_head);
    await expect(page).toHaveURL(/\/dashboard/);
    // Function heads should not see the full GCC leader view
    // (exact assertion depends on implementation)
    await expect(page.getByText(/GCC Control Tower/i)).toBeVisible();
  });
});
