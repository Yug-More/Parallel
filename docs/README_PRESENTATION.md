# Parallel product tour

[README](../README.md) · [Desktop GIF](assets/readme/walkthrough.gif) · [Mobile GIF](assets/readme/walkthrough-mobile.gif) · [Static opening frame](assets/readme/walkthrough-static.png)

## Static tour

<picture>
  <source media="(max-width: 640px)" srcset="assets/readme/walkthrough-mobile-static.png">
  <img src="assets/readme/walkthrough-static.png" alt="The synthetic Orbit Billing workspace shows a blocked task and an accepted decision to pause webhook retries.">
</picture>

1. **Start in the workspace.** The project overview shows tasks and decisions. A teammate reports a duplicate invoice in the shared conversation. The accepted decision links the original message and the task investigating the duplicate.
2. **Ask for evidence.** “Why pause webhook retries?” returns lexical matches. Opening the cited Markdown passage shows the replay test. The excerpt is the team's own text.
3. **Queue Delivery.** The owner supplies two task titles. The planner preserves the steps and the researcher retrieves matching evidence. Both child runs complete before the coordinator combines their results.
4. **Inspect the proposal.** The owner checks the titles, prerequisite, expiry and hash before confirming. Approval alone creates no tasks.
5. **Verify the effect.** The worker rechecks the plan, commits the two tasks with their prerequisite and records both IDs. The second task cannot finish before the first. The replay itself remains work for the team.

<p align="center">
  <img src="assets/readme/decision-sources.png" width="400" alt="Accepted decision with its rationale, tradeoffs, message and task sources">
  <img src="assets/readme/executed-plan.png" width="400" alt="Executed task plan with the two task IDs in the worker receipt">
</p>

## Reproduce the capture

Use a fresh checkout with Python 3.12 or 3.13 and Node 22.12+. From the repository root in Bash, set up the [development dependencies](DEVELOPMENT.md) and a temporary environment for the GIF encoder.

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements-dev.txt
(cd parallel-frontend && npm ci && npx playwright install chromium)
tools_dir=$(mktemp -d)
python3 -m venv "$tools_dir/encoder"
"$tools_dir/encoder/bin/python" -m pip install Pillow==12.1.1
```

Keep ports 15175 and 18001 free. Run the capture from the repository root, with the same shell variables.

```bash
export PARALLEL_TOUR_DIR="$tools_dir/frames"
mkdir "$PARALLEL_TOUR_DIR"
(cd parallel-frontend && PARALLEL_TEST_PYTHON=../backend/.venv/bin/python \
  npx playwright test -c ../docs/presentation/playwright.config.mjs --reporter=list)
node docs/presentation/compose.mjs "$PARALLEL_TOUR_DIR"
"$tools_dir/encoder/bin/python" docs/presentation/encode.py \
  "$PARALLEL_TOUR_DIR" "$tools_dir/output"
```

The [capture](presentation/tour.spec.mjs) uses the [browser configuration](presentation/playwright.config.mjs) and [disposable server](../backend/tests/e2e_server.py). It registers two synthetic accounts, accepts an invitation and seeds messages, tasks and a decision through authenticated requests. The browser uploads the file, asks the question, inspects a citation, runs Delivery and confirms the plan. The test verifies the approval response, receipt hash, both task IDs, their initial states and the prerequisite through the API and task editor. The server runs the application’s worker functions in a test loop against migrated temporary SQLite. No external repository or model calls are needed.

The [composition script](presentation/compose.mjs) uses unmodified Chromium captures at double pixel density. The first scene shows the project overview before the conversation. The phone edit uses responsive views at 430 pixels and at 480 pixels for the long objective. The walkthrough and stills can be regenerated together in one run. The dark surround, headings, progress indicator and task comparison are editorial. The [encoder](presentation/encode.py) uses a shared palette and retains lossless PNGs. The cut removes processing waits. It does not measure execution time. IDs, timestamps, hashes and system fonts can vary.

Inspect the raw captures and every cut in `$PARALLEL_TOUR_DIR/edit` before copying reviewed output into `docs/assets/readme/`. Check clipping, the order of evidence, synthetic content and receipt consistency after UI changes. Keep temporary files out of Git. The existing [product reference captures](screenshots/product/) and [baseline showcase test](../parallel-frontend/tests/showcase.spec.js) serve separate purposes.

## Engineering figures

Run the [standard-library generator](presentation/figures.py) from the repository root. It writes to a fresh directory so reviewers can compare the outputs before replacing any files.

```bash
figures=$(mktemp -d)
python3 docs/presentation/figures.py "$figures"
for svg in "$figures"/*.svg; do
  cmp "$svg" "docs/assets/readme/$(basename "$svg")" || exit 1
done
```

The layout source is in Python. Each SVG carries one set of labels and paths. An internal `prefers-color-scheme` rule selects dark colors where supported. The default is light. No scripts or remote fonts are needed. Update the source and regenerate when the design changes. Compare rendered labels and connectors at an 838-pixel article width and check narrow variants on a phone. Detailed reference figures have separate full-size links.

| View | Basis for review |
| --- | --- |
| [Runtime](assets/readme/architecture.svg) · [Phone](assets/readme/architecture-mobile.svg) | [Process and module map](ARCHITECTURE.md#modules-and-boundaries) |
| [Delegation](assets/readme/intelligent-workflows.svg) · [Phone](assets/readme/intelligent-workflows-mobile.svg) | [Fixed contracts and composition](../backend/orchestration.py) |
| [Approval sequence](assets/readme/approval-sequence.svg) · [Run states](assets/readme/run-states.svg) | [Transaction and failure boundaries](AGENT_ORCHESTRATION.md#delivery-sequence) |
| [Schema](assets/readme/data-model.svg) · [Knowledge](assets/readme/knowledge-retrieval.svg) | [Key relationships](DATA_MODEL.md#relationship-map) and [answer processing](ARCHITECTURE.md#evidence-flow) |
| [Results](assets/readme/retrieval-evaluation.svg) · [Phone](assets/readme/retrieval-evaluation-mobile.svg) | The generator checks averages and denominators against per-case values from the [frozen pilot](final-evaluation/pilot.json). Both axes span zero to one. Open circles identify the default. |

The diagrams are source-guided selections. They do not introspect runtime code. The existing [light](assets/readme/wordmark-light.png) and [dark](assets/readme/wordmark-dark.png) wordmarks are reused unchanged. Verify theme, narrow screens and reduced motion in a rendered preview. Clients that ignore picture sources can follow the static tour link. Hosted rendering requires a separate check after publication.
