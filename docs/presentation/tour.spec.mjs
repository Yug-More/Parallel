import { createRequire } from "node:module";
import { randomUUID } from "node:crypto";
import { join } from "node:path";

const require = createRequire(new URL("../../parallel-frontend/package.json", import.meta.url));
const { test, expect } = require("@playwright/test");

test("trace a duplicate invoice from the first message to a task receipt", async ({
  page, browser, context,
}) => {
  test.setTimeout(120000);
  const api = "http://127.0.0.1:18001";
  const out = process.env.PARALLEL_TOUR_DIR;
  console.log("Tour frames", out);
  const button = (name) => page.getByRole("button", { name, exact: true });
  const section = async (name) => {
    await button(name).click();
    await expect(page.locator("main h2").first()).toBeVisible();
  };
  const shot = async (name, target = page) => {
    await page.evaluate(() => document.fonts.ready);
    await page.mouse.move(0, 0);
    await target.screenshot({
      path: join(out, name + ".png"),
      animations: "disabled",
      ...(target === page ? { fullPage: true } : {}),
    });
  };
  const phone = async (name, target, width = 430) => {
    const original = page.viewportSize();
    await page.setViewportSize({ width, height: 1080 });
    await shot("phone-" + name, target);
    await page.setViewportSize(original);
  };
  const create = async (client, endpoint, data) => {
    const res = await client.request.post(api + endpoint, { data });
    expect(res.status(), endpoint).toBe(201);
    return res.json();
  };
  const teammate = await browser.newContext();
  for (const [client, name] of [[context, "Casey"], [teammate, "Riley"]]) {
    await create(client, "/auth/register", {
      name, email: name.toLowerCase() + "@example.test", password: randomUUID(),
    });
  }
  await page.setViewportSize({ width: 1200, height: 900 });
  await page.goto("/");
  await page.getByLabel("New workspace").fill("Orbit Billing");
  await button("Create workspace").click();
  await expect(page.getByRole("heading", { name: "Orbit Billing", exact: true })).toBeVisible();
  const ws = "/workspaces/" + await page.getByLabel("Workspace", { exact: true }).inputValue();
  await section("Members");
  await page.getByLabel("Invite registered user by email").fill("riley@example.test");
  await button("Invite collaborator").click();
  const peer = await teammate.newPage();
  await peer.goto("/");
  await peer.getByRole("button", { name: /^Invitations \(/ }).click();
  await peer.getByRole("button", { name: "Accept invitation" }).click();
  await expect(page.getByText("owner · 2 members", { exact: true })).toBeVisible();

  const note = await create(teammate, ws + "/messages", {
    content: "I replayed the same webhook twice. We issued two invoices for one order.",
  });
  await create(context, ws + "/messages", {
    content: "Let’s pause webhook retries until the replay test produces one invoice.",
  });
  const sample = await create(context, ws + "/tasks", {
    title: "Capture a test order", status: "done",
  });
  const trial = await create(context, ws + "/tasks", {
    title: "Isolate the duplicate invoice", status: "in_progress",
    description: "Trace both invoices back to the same order.", dependency_ids: [sample.id],
  });
  await create(context, ws + "/tasks", {
    title: "Resume webhook retries", priority: "high", status: "blocked", dependency_ids: [trial.id],
  });
  const title = "Pause webhook retries";
  await create(context, ws + "/decisions", {
    title, status: "accepted",
    context: "Two invoices were issued for one order.",
    statement: "Keep retries off until a replay creates just one invoice.",
    rationale: "A repeated event must be safe to process twice.",
    alternatives: "Retry only failed requests.",
    tradeoffs: "Failed deliveries need manual review while retries are off.",
    sources: [{ kind: "message", id: note.id }, { kind: "task", id: trial.id }],
  });
  await section("Documents");
  await page.getByLabel("Document title").fill("Webhook retries · Replay test");
  await page.getByLabel("Text, Markdown or PDF file").setInputFiles({
    name: "replay-test.md", mimeType: "text/markdown",
    buffer: Buffer.from("Why pause webhook retries? One order produced two invoices.\n\nReplay the webhook twice. Verify one invoice before enabling retries."),
  });
  await button("Upload document").click();
  await expect(page.getByRole("article").filter({ hasText: "Replay test" })).toContainText("ready");
  await section("Overview");
  await expect(page.getByRole("region", { name: "Project overview" })).toContainText(title);
  await shot("overview");
  await phone("overview", page);
  await section("Conversation");
  await expect(page.getByText(/Let’s pause webhook retries/)).toBeVisible();
  await shot("messages");
  await phone("messages", page.getByRole("log"));
  await section("Decisions");
  await page.locator(".record-choice").filter({ hasText: title }).click();
  await expect(page.locator(".record-detail")).toContainText("A repeated event");
  await page.setViewportSize({ width: 500, height: 990 });
  await button("Switch to dark theme").click();
  await shot("decision", page.locator(".record-detail"));
  await button("Switch to light theme").click();
  await page.setViewportSize({ width: 1200, height: 900 });

  await section("Ask workspace");
  await page.setViewportSize({ width: 660, height: 990 });
  const question = page.getByLabel("Project question");
  for (const [i, words] of ["Why", " pa", "use", " web", "hook", " ret", "ries", "?"].entries()) {
    await question.pressSequentially(words);
    await shot("ask-" + i, page.locator(".project-form"));
    await phone("ask-" + i, page.locator(".project-form"));
  }
  await page.setViewportSize({ width: 1200, height: 900 });
  await button("Ask with evidence").click();
  const evidence = page.getByRole("article").filter({ hasText: "Why pause webhook retries?" }).first();
  const source = evidence.getByRole("button", { name: /document · Webhook retries/ }).first();
  await expect(source).toBeVisible();
  await shot("answer", evidence);
  await phone("answer", source.locator("../.."));
  await source.click();
  const dialog = page.getByRole("dialog", { name: "Project source" });
  await expect(dialog).toContainText("Replay the webhook twice");
  await shot("source", dialog);
  await phone("source", dialog);
  await button("Close source").click();

  await section("Agents & approvals");
  await page.setViewportSize({ width: 660, height: 990 });
  await page.getByLabel("Agent capability").selectOption("local.delivery.v1");
  const steps = ["Replay the webhook twice", "Verify one invoice"];
  await page.getByLabel("Run objective").fill(steps.join("; "));
  await shot("queue", page.locator(".new-run-form"));
  await phone("queue", page.locator(".new-run-form"), 480);
  await page.setViewportSize({ width: 1200, height: 900 });
  await button("Queue run").click();
  const run = page.getByRole("article", { name: "Run details" });
  await expect(run.locator(".status-badge")).toHaveText("completed", { timeout: 20000 });
  for (const child of ["local.plan.v1", "local.research.v1"]) {
    await expect(run).toContainText(child + " · completed");
  }
  await shot("delegation", run);
  await phone("delegation", run);
  const plan = page.locator(".native-action-item").filter({ hasText: "Create task plan" });
  await expect(plan).toHaveCount(1);
  await expect(plan).toContainText("Plan evidence");
  await shot("pending", plan);
  await phone("pending", plan);
  await button("Approve task plan").click();
  await expect(page.getByLabel("Exact task effect")).toContainText("requires previous step");
  for (const step of steps) await expect(page.getByLabel("Exact task effect")).toContainText(step);
  await shot("review", page.getByRole("dialog"));
  await phone("review", page.getByRole("dialog"));
  const approval = page.waitForResponse((r) => r.url().endsWith("/approve") && r.ok());
  await button("Confirm").click();
  expect((await (await approval).json()).state).toBe("approved");
  await expect(plan.getByRole("heading", { name: "Execution receipt" })).toBeVisible({ timeout: 15000 });
  await shot("executed", plan);
  await phone("executed", plan);
  await page.setViewportSize({ width: 500, height: 990 });
  await shot("receipt", plan);
  await page.setViewportSize({ width: 1200, height: 900 });
  const read = async (path) => (await context.request.get(api + ws + path)).json();
  const { items: [proposal] } = await read("/action-proposals");
  expect(proposal.state).toBe("executed");
  expect(proposal.receipt.payload_hash).toBe(proposal.payload_hash);
  const ids = proposal.receipt.resources.map((r) => r.id);
  expect(ids).toHaveLength(2);
  for (const [i, id] of ids.entries()) {
    const task = await read("/tasks/" + id);
    expect(task.title).toBe(steps[i]);
    expect(task.status).toBe("todo");
    expect(task.dependencies.map((t) => t.id)).toEqual(i ? [ids[0]] : []);
  }
  await section("Tasks");
  await page.locator(".task-row").filter({ hasText: steps[1] }).click();
  await expect(page.getByLabel("Prerequisite tasks")).toHaveValues([ids[0]]);
  await shot("tasks", page.locator(".task-layout"));
  await phone("tasks", page.locator(".task-list"));
  await teammate.close();
});
