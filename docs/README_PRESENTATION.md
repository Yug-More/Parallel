# README presentation and capture

The README leads with the authentic Parallel wordmark and a real release-review walkthrough, followed by capabilities, historical recognition, architecture, evaluation and setup.

## Reproduce the walkthrough

Install the backend development dependencies, frontend dependencies and Chromium as described in [Development](DEVELOPMENT.md). From `parallel-frontend`, with the test ports free, run

```bash
PARALLEL_TEST_PYTHON=../backend/.venv/bin/python npx playwright test tests/showcase.spec.js
```

The test starts an isolated API with temporary SQLite storage and a test worker loop. It creates synthetic accounts and records, asks a lexical question, opens the source, queues a delivery coordinator, reviews and confirms the exact task plan, and waits for its receipt. The decision is seeded through the authenticated API. No paid model or external service is called.

The test writes baseline captures to Playwright's output directory. The README GIF was edited from that workflow with additional Chromium frames. To recreate the edit, capture the evidence scroll in 13 steps from 0 to 445 px, then open “Validate rollback checklist” on the task board after execution. Frame the key panels at 1200 × 750, use a shared GIF palette, and hold longer on the approval and receipt. Crop the receipt panel from the same run for the standalone image. The static overview and original evidence capture remain in `docs/screenshots/product/`.

## Diagram

[Architecture SVG](assets/readme/architecture.svg) is its own editable source. The browser reaches FastAPI through session and membership checks. Domain services and the separate worker share SQLAlchemy persistence. Native effects and receipts are committed by the worker after approval and revalidation. Optional adapters are explicitly configured. [Architecture](ARCHITECTURE.md) contains the detailed Mermaid views and transaction boundaries.

GitHub supports the HTML and image formats used by the README, but final rendering depends on GitHub's sanitizer and image delivery. Local rendering cannot verify the hosted page or its theme behavior.
