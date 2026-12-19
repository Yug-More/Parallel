// Compose editorial frames separately from the unmodified application.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const { chromium } = createRequire(new URL("../../parallel-frontend/package.json", import.meta.url))("playwright");
const input = process.argv[2];
if (!input) throw new Error("Pass the directory printed by the capture test");
const out = join(input, "edit");
mkdirSync(out, { recursive: true });
const shots = ["messages", "overview", "answer", "source", "queue", "delegation", "pending",
  "review", "executed", "tasks", "decision", "receipt", ...Array.from({ length: 8 }, (_, i) => "ask-" + i)];
shots.push(...shots.filter(name => !["decision", "receipt"].includes(name)).map(name => "phone-" + name));
const images = Object.fromEntries(shots.map(name => [
  name, readFileSync(join(input, name + ".png")).toString("base64"),
]));

// All rectangles are in the original page's CSS pixels at a 2x device scale.
const frames = [];
function hold(step, title, shot, crop, duration, layout = "wide") {
  frames.push({ step, title, shot, crop, duration, layout });
}
hold(1, "One workspace for the whole team.", "overview", [246, 308, 932, 416], 2350);
hold(1, "A teammate flags a duplicate invoice.", "messages", [267, 321, 550, 190], 2950);
for (let i = 0; i < 8; i++) {
  hold(2, "Ask what happened.", "ask-" + i, [6, 8, 616, 274], i === 7 ? 1250 : 110);
}
hold(2, "Follow the citation to the test file.", "answer", [9, 559, 546, 224], 2300);
hold(2, "Read the original replay instructions.", "source", [13, 96, 608, 188], 2050);
hold(3, "Give Delivery two explicit steps.", "queue", [7, 417, 614, 263], 2050);
hold(3, "The planner and researcher finish.", "delegation", [6, 206, 594, 214], 1900);
for (let i = 1; i < 9; i++) {
  const y = Math.round(206 + 214 * (1 - Math.cos(Math.PI * i / 9)) / 2);
  hold(3, "The planner and researcher finish.", "delegation", [6, y, 594, 214], 50);
}
hold(3, "The coordinator proposes two tasks.", "delegation", [6, 420, 594, 214], 2350);
hold(4, "Review the plan and its evidence.", "pending", [0, 0, 750, 387], 2750);
hold(4, "Only the owner can approve.", "review", [3, 4, 474, 476], 3650, "review");
hold(5, "Both tasks start in To Do.", "tasks", [0, 0, 378, 272], 2350, "board");
hold(5, "The receipt identifies both tasks.", "executed", [0, 205, 754, 244], 2800);

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.evaluate(async (images) => {
    window.shots = {};
    for (const [name, encoded] of Object.entries(images)) {
      const image = new Image();
      image.src = "data:image/png;base64," + encoded;
      await image.decode();
      window.shots[name] = image;
    }
  }, images);
  function draw({ frame, scale = 1.5, still, phone = false }) {
    const canvas = document.createElement("canvas");
    canvas.width = still ? 936 : scale * (phone ? 420 : 900);
    canvas.height = still ? 1236 : scale * (phone ? 470 : 536);
    const c = canvas.getContext("2d");
    c.scale(still ? 2 : scale, still ? 2 : scale);
    c.imageSmoothingQuality = "high";
    const red = "#ff736a", teal = "#76dac6", white = "#ffffff", ink = "#161b22";
    const rounded = (x, y, w, h, r, fill, border) => {
      c.beginPath();
      c.roundRect(x, y, w, h, r);
      if (fill) { c.fillStyle = fill; c.fill(); }
      if (border) { c.strokeStyle = border; c.lineWidth = 1; c.stroke(); }
    };
    function capture(name, [sx, sy, sw, sh], x, y, w, h, radius = 0) {
      const img = window.shots[name];
      if ((sx + sw) * 2 > img.width || (sy + sh) * 2 > img.height) throw Error("Invalid crop " + name);
      const k = Math.min(w / sw, h / sh);
      c.save();
      rounded(x, y, w, h, radius);
      c.clip();
      c.drawImage(img, sx * 2, sy * 2, sw * 2, sh * 2,
        x + (w - sw * k) / 2, y + (h - sh * k) / 2, sw * k, sh * k);
      c.restore();
    }
    if (still) {
      if (still === "decision") {
        capture(still, [0, 0, 468, 598], 0, 10, 468, 598, 10);
      } else {
        rounded(0.5, 10.5, 467, 597, 9, white, "#c6d0da");
        capture(still, [0, 0, 434, 573], 17, 22, 434, 573);
      }
      return canvas.toDataURL();
    }

    const { step, title, shot, crop, layout } = frame;
    const accent = step === 5 ? teal : red;
    const text = (str, x, y, size, weight = 650, color = white, mono = false) => {
      c.font = weight + " " + size + "px " + (mono ? "Menlo, monospace" : "system-ui, sans-serif");
      c.fillStyle = color;
      if (c.measureText(str).width + x > (phone ? 410 : 874)) throw Error("Title overflow " + str);
      c.fillText(str, x, y);
    };
    rounded(0, 0, 900, 536, 0, ink);
    const label = ["PROJECT CONTEXT", "SOURCE EVIDENCE", "LOCAL COORDINATION", "OWNER REVIEW", "EXECUTION RECEIPT"][step - 1];
    if (phone) {
      // Compose the phone cut from a separate responsive view of these records.
      const result = crop[1] === 420;
      const scenes = {
        overview: ["A shared project workspace.", [10, 636, 410, 380], "Two teammates investigate a blocked task."],
        messages: ["Riley reports a duplicate.", [0, 55, 364, 211], "Casey records the decision to pause retries."],
        ask: [title, [6, 8, 386, 268], "Search the records this member can read."],
        answer: ["Follow the citation.", [0, 0, 364, 204], "The excerpt links to a document revision."],
        source: ["Inspect the test file.", [7, 141, 382, 245], "The instructions come from the team."],
        queue: ["Queue two explicit steps.", [6, 441, 436, 282], "Delivery delegates planning and research."],
        delegation: [
          result ? "Two tasks proposed." : "Both child runs finish.",
          [5, 274 + Math.round((crop[1] - 206) * 205 / 214), 388, 258],
          result ? "The task board is still unchanged." : "The coordinator checks shared context.",
        ],
        pending: ["Check the evidence.", [0, 270, 364, 318], "The owner can approve or reject the plan."],
        review: ["Only the owner can approve.", [8, 138, 382, 331], "The worker must still recheck the plan."],
        tasks: [title, [0, 0, 398, 273], "Verification depends on the replay."],
        executed: ["Verify the receipt.", [0, 532, 364, 161], "The receipt identifies both new tasks."],
      };
      const [heading, region, note] = scenes[shot.startsWith("ask") ? "ask" : shot];
      text("0" + step + " / 05", 18, 34, 14, 650, accent, true);
      text(label, 91, 34, 13, 600, "#d0dae5", true);
      for (let i = 1; i <= 5; i++) {
        rounded(267 + (i - 1) * 28, 26, 23, 3, 1.5, i < step ? red : "#48515d");
      }
      text(heading, 18, 82, 26);
      const bg = { source: "#f6f8fa", review: "#f6f8fa", overview: "#f6f8fa" }[shot] || white;
      rounded(14, 108, 392, 308, 10, bg);
      capture("phone-" + shot, region, 22, 115, 376, 294, 5);
      text(note, 18, 448, 16, 500, "#d0dae5");
      return canvas.toDataURL();
    }
    text("0" + step + " / 05", 38, 47, 17, 650, accent, true);
    text(label, 135, 47, 17, 600, "#d0dae5", true);
    for (let i = 1; i <= 5; i++) {
      rounded(603 + (i - 1) * 53, 38, 46, 4, 2, i < step ? red : "#48515d");
    }
    if (layout === "review") {
      text("Only the owner", 38, 173, 38);
      text("can approve.", 38, 222, 38);
      text("The worker must still", 38, 300, 23, 450, "#c5ceda");
      text("check the plan, access", 38, 334, 23, 450, "#c5ceda");
      text("and project context.", 38, 368, 23, 450, "#c5ceda");
      capture(shot, crop, 437, 78, 428, 430, 12);
    } else if (layout === "board") {
      text(title, 38, 103, 37);
      text("TASK BOARD", 38, 166, 16, 600, teal, true);
      text("PREREQUISITE FOR STEP 2", 451, 166, 16, 600, teal, true);
      capture(shot, crop, 38, 182, 383, 275, 9);
      rounded(451, 182, 411, 139, 9, white);
      capture(shot, [410, 548, 493, 145], 453, 184, 407, 135, 8);
      text("The team must mark", 455, 377, 22, 500);
      text("the replay done before", 455, 410, 22, 500);
      text("closing the second task.", 455, 443, 22, 500);
    } else {
      text(title, 38, 103, 36);
      const bg = { overview: "#f6f8fa", source: "#f6f8fa", review: "#f6f8fa" }[shot] || white;
      rounded(38, 136, 824, 364, 12, bg);
      const pad = shot === "overview" ? 0 : shot === "pending" || shot === "executed" ? 15 : 10;
      capture(shot, crop, 38 + pad, 136 + pad, 824 - 2 * pad, 364 - 2 * pad, 9);
    }
    return canvas.toDataURL();
  }
  function save(name, url) {
    writeFileSync(join(out, name + ".png"), Buffer.from(url.split(",")[1], "base64"));
  }
  for (const [i, frame] of frames.entries()) {
    save(String(i), await page.evaluate(draw, { frame }));
    save("phone-" + i, await page.evaluate(draw, { frame, phone: true, scale: 2 }));
  }
  save("poster", await page.evaluate(draw, { frame: frames[0], scale: 2 }));
  for (const still of ["decision", "receipt"]) save(still, await page.evaluate(draw, { still }));
  writeFileSync(join(out, "timeline.json"), JSON.stringify(frames));
  console.log("Rendered", frames.length, "frames over", frames.reduce((t, f) => t + f.duration, 0), "ms");
} finally {
  await browser.close();
}
