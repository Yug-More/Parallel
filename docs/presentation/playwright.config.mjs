import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import base from "../../parallel-frontend/playwright.config.mjs";

const frontend = fileURLToPath(new URL("../../parallel-frontend/", import.meta.url));
process.env.PARALLEL_TOUR_DIR ||= mkdtempSync(join(tmpdir(), "parallel-tour-"));

export default {
  ...base,
  testDir: ".",
  testMatch: "tour.spec.mjs",
  outputDir: mkdtempSync(join(tmpdir(), "parallel-tour-results-")),
  globalTeardown: join(frontend, "tests/cleanup.mjs"),
  webServer: base.webServer.map((server) => ({ ...server, cwd: frontend })),
  use: { ...base.use, trace: "off", reducedMotion: "reduce", deviceScaleFactor: 2 },
};
