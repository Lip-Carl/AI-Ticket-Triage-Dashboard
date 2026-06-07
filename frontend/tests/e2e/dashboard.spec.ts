import { expect, test } from "@playwright/test";
import path from "node:path";
import { fileURLToPath } from "node:url";

const dirname = path.dirname(fileURLToPath(import.meta.url));
const sampleCsv = path.resolve(dirname, "../../../data/sample_tickets.csv");

test("imports tickets, runs async triage, edits review, and records audit log", async ({ page }) => {
  await page.goto("/");

  await page.getByTestId("idempotency-key").fill("e2e-import");
  await page.getByTestId("csv-file-input").setInputFiles(sampleCsv);
  await expect(page.getByText(/Imported 1000 tickets/)).toBeVisible();

  await page.getByTestId("async-job-button").click();
  await expect(page.getByText(/Queued async job JOB-/)).toBeVisible();
  await expect(page.getByText(/COMPLETED|RUNNING|QUEUED/)).toBeVisible();

  await page.getByText("TKT-SYN-", { exact: false }).first().click();
  await page.getByTestId("review-status").selectOption("REVIEWED");
  await page.getByTestId("review-priority").selectOption("HIGH");
  await page.getByTestId("review-summary").fill("E2E reviewer summary for portfolio workflow.");
  await page.getByTestId("review-reply").fill("Hi, our team is reviewing this and will follow up shortly.");
  await page.getByTestId("save-review").click();

  await expect(page.getByText(/Saved review for TKT-SYN-/)).toBeVisible();
  await expect(page.getByText("review update")).toBeVisible();
  await expect(page.getByText(/status:/)).toBeVisible();
});

test("reviewer role cannot change prompt configuration", async ({ page }) => {
  await page.goto("/");

  await page.getByRole("button", { name: "Reviewer" }).click();
  await page.getByTestId("prompt-version").fill("blocked-reviewer-prompt");
  await page.getByTestId("prompt-template").fill("This reviewer prompt update should be blocked by demo RBAC validation.");
  await page.getByRole("button", { name: "Save Prompt" }).click();

  await expect(page.getByText("Admin role required")).toBeVisible();
});
