<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/wordmark-dark.png">
  <img src="docs/assets/readme/wordmark-light.png" width="216" alt="Parallel">
</picture>
</p>

**Parallel connects project knowledge, multi-agent workflows and human-approved actions.**

Teams share conversations, documents, tasks, dependencies and source-linked decisions in one persistent workspace. Local AI agents retrieve evidence and propose a plan. After owner approval, a worker rechecks the plan, creates the tasks and records their IDs in a receipt.

**6 local agent contracts** (2 coordinators)&nbsp;· **215&nbsp;backend&nbsp;tests**&nbsp;· **16&nbsp;Chromium&nbsp;journeys**

[Product&nbsp;demo](#product-demo) · [Architecture](#architecture) · [Agent&nbsp;workflows](#agent-workflows)&nbsp;· [Evaluation](#evaluation) · [Recognition](#recognition) · [Quick&nbsp;start](#quick-start)

<p>
<a name="product-demo"></a>
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 640px)" srcset="docs/assets/readme/walkthrough-mobile-static.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/readme/walkthrough-static.png">
  <source media="(max-width: 640px)" srcset="docs/assets/readme/walkthrough-mobile.gif">
  <img src="docs/assets/readme/walkthrough.gif" alt="A team reviews its workspace, follows a citation to a document, and runs planning and research. The owner approves two linked tasks and checks the execution receipt.">
</picture>
</p>

*In this synthetic workspace, the team traces a decision back to a conversation and a test document.* [Full size](docs/assets/readme/walkthrough.gif) · [Static tour](docs/README_PRESENTATION.md#static-tour)

## Project records and evidence

- **Decisions retain their sources.** Each correction preserves the previous version, its rationale and source snapshots.
- **Answers depend on current access.** Lexical search ranks workspace records and document passages. Reopening an answer rechecks each citation. If evidence changed or became unavailable, Parallel hides the claims.
- **Tasks enforce prerequisites.** The server rejects stale edits and dependency cycles. In the demo, the team must finish the webhook replay before closing the invoice check.

<p align="center">
  <img src="docs/assets/readme/decision-sources.png" width="400" alt="The accepted decision links Riley’s message and the investigation task. Retries stay off until a repeated webhook produces only one invoice.">
  &nbsp; <img src="docs/assets/readme/executed-plan.png" width="400" alt="The executed plan lists two tasks, their order, six sources and a receipt with both new task IDs.">
</p>

*The decision records why retries stopped. The receipt identifies two new To do tasks. The replay itself is still pending.*

## Architecture

The React client polls a FastAPI modular monolith. A separate Python worker polls the shared database. Queued runs, attempts and outcomes survive browser sessions.

<p>
<picture>
  <source media="(max-width: 640px)" srcset="docs/assets/readme/architecture-mobile.svg">
  <img src="docs/assets/readme/architecture.svg" alt="React calls FastAPI over HTTP. FastAPI and the Python worker share SQLite or PostgreSQL through SQLAlchemy. The worker isolates PDF extraction in a subprocess.">
</picture>
</p>

**What if a member loses access mid-run?** The API verifies a live session and authorizes the run under a workspace lock. The worker computes outside the transaction, then locks again to check its lease, membership and project context. If the requester lost access, the run fails.

Passage IDs are stable within each document revision. Archiving a document or revoking an import can invalidate earlier reports.

[Component map](docs/ARCHITECTURE.md#modules-and-boundaries) · [Database ER diagram](docs/DATA_MODEL.md#relationship-map) · [Knowledge retrieval pipeline](docs/ARCHITECTURE.md#evidence-flow)

## Agent workflows

**Handoff** combines project status with a check for blocked tasks. **Delivery** pairs planning with evidence retrieval. Both use deterministic local contracts with no model calls, shell commands or external writes.

The API saves a parent and two child runs in one transaction. The parent waits for both results and compares their context fingerprints before combining them.

<p>
<picture>
  <source media="(max-width: 640px)" srcset="docs/assets/readme/intelligent-workflows-mobile.svg">
  <img src="docs/assets/readme/intelligent-workflows.svg" alt="Handoff combines Status and Dependencies. Delivery combines Plan and Research. A root run can save a task proposal when there are new steps.">
</picture>
</p>

Delivery’s planner uses the team’s explicit steps. Its researcher returns matching excerpts or abstains.

1. The owner reviews the tasks and prerequisites. Approval applies only to the exact payload identified by its hash.
2. The worker checks expiry, current ownership and requester membership. It rebuilds the plan and stops if the context, payload or hash differs.
3. One transaction then creates up to five tasks, their prerequisites and a receipt with the task IDs.

Publishing a report requires separate approval. Cancellation discards late results. Retrying a failed top-level run preserves the original failure.

[Contract implementation](backend/orchestration.py) · [Run state machine](docs/AGENT_ORCHESTRATION.md#run-lifecycle) · [Approval and execution sequence](docs/AGENT_ORCHESTRATION.md#delivery-sequence) · [Task executor](backend/actions.py)

## Evaluation

Default lexical search reached **90% macro recall@5 on 40 frozen synthetic queries** and **0.818 MRR on 32 answerable queries**. Developers labeled the sources without independent review.

<p>
<picture>
  <source media="(max-width: 640px)" srcset="docs/assets/readme/retrieval-evaluation-mobile.svg">
  <img src="docs/assets/readme/retrieval-evaluation.svg" alt="Frozen recall@5 and MRR. Legacy 0.850 and 0.771. Coverage 0.900 and 0.818. Focused 0.900 and 0.839. Character hybrid 0.800 and 0.725.">
</picture>
</p>

Mean reciprocal rank (MRR) averages the reciprocal of the first relevant rank, with zero for misses. Recall and both precision measures average all 40 cases. On the eight expecting no match, only an empty result earns full recall and returned-set precision.

Default precision averaged **0.773** over returned results. Strict precision@5 was **0.170** because every query contributes five slots, including unfilled ones.

**Reproduction.** All three lexical modes matched the frozen scores. The untrained character hybrid scored **0.709375 MRR** on a fresh build versus **0.725** frozen. It [breaks ties by source ID](backend/semantic.py). Rebuilding the documents changed those IDs and moved one relevant passage from first to second.

The default missed a paraphrase, a synonym and a Spanish query. It also returned two results for a question expecting none. [Method and limitations](docs/RETRIEVAL_EVALUATION.md) · [Frozen data](docs/final-evaluation/pilot.json)

## Engineering verification

| Check | What it exercises |
| --- | --- |
| Backend tests | Workspace isolation, migrations, ingestion, lease recovery and approval replay |
| Chromium journeys | Collaboration, citations, receipts and responsive layouts across both themes |
| PostgreSQL and Compose | Concurrent writes, populated upgrades, isolated restore and worker startup |

[Validation report](docs/FINAL_VALIDATION_REPORT.md) · [Latest CI](https://github.com/Yug-More/Parallel/actions/workflows/verify.yml)

The [main run for `c14abb0`](https://github.com/Yug-More/Parallel/actions/runs/50354996082) passed five of six jobs, including Python 3.12 and 3.13. The [frontend job](https://github.com/Yug-More/Parallel/actions/runs/50354996082/job/155341899486) stopped at `npm audit` before browser tests. The local audit flagged `cross-spawn` (critical) and `semver` (moderate).

## Recognition

Earlier team prototypes earned **four awards across three events**. [Project history and evidence](docs/PROJECT_HISTORY.md)

| Event | Team result |
| --- | --- |
| Scoop AI Hackathon · Silicon Valley Bowl | [**Joint second place**](https://neonewstoday.com/ai/neo-and-spoonos-announce-winners-of-scoop-ai-hackathon-silicon-valley-bowl/) |
| Meet the Vibes with TRAE Friends @ Silicon Valley | [**First place** in the pitch and demo event](https://www.linkedin.com/company/ainovoco/) |
| Continual Learning Hackathon | [**Composio Best of Use**](https://devpost.com/software/parallel) and [**Best Voice agent using Plivo**](https://devpost.com/software/parallel) |

## Quick start

Use Bash, Python 3.12 or 3.13 and Node.js 22.12+. Start three terminals in the same parent directory. The local SQLite setup needs no provider keys.

**1 · API** — Clone the project, create a private `.env` and migrate SQLite.

```bash
git clone https://github.com/Yug-More/Parallel.git
cd Parallel/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python - <<'PY'
import os, secrets
os.umask(0o077)
with open(".env", "x") as config:
    print("SECRET_KEY=" + secrets.token_hex(32), file=config)
PY
python migrate.py
uvicorn main:app
```

**2 · Worker** — Use the same database and configuration.

```bash
cd Parallel/backend
.venv/bin/python worker.py
```

**3 · Frontend** — Serve the workspace on port 5174.

```bash
cd Parallel/parallel-frontend
npm ci
npm run dev -- --strictPort
```

Open [localhost:5174](http://localhost:5174), register and post a message about duplicate invoices. In **Agents & approvals**, select **Delivery coordinator** and enter `Replay the webhook twice; Verify one invoice`. Queue the run, review the proposal, confirm it and compare the receipt with **Tasks**.

For existing databases, back up and verify restoration before migrating. [Setup and troubleshooting](docs/DEVELOPMENT.md) · [Compose and reproduction](docs/REPRODUCIBILITY.md)

## Source guide

- **System** · [Architecture](docs/ARCHITECTURE.md) · [Database](docs/DATA_MODEL.md) · [Authorization](docs/SECURITY.md) · [Operations](docs/OPERATIONS.md)
- **Development** · [Workspace guide](docs/PRODUCT_DOCUMENTATION.md) · [API routers](backend/api) · [Tests](backend/tests) · [Evaluation harness](backend/evaluation/pilot.py) · [Capture and figures](docs/README_PRESENTATION.md)
- **Scope** · [Integrations](docs/INTEGRATIONS.md) · [Validation gaps](docs/EXTERNAL_VALIDATION_CHECKLIST.md) · [Roadmap](docs/DEVELOPMENT_ROADMAP.md)

Local text, Markdown and text-bearing PDF ingestion work without provider keys. GitHub imports are opt-in and read-only. Private GitHub App access, cited model answers and embedding adapters require separate configuration. Live private access and trained-model quality remain unverified. Historical voice and SMS integrations are disabled.

Parallel began as a team project with **Yug Amol More, Sean Aminov, Severin Spagnola and Nayab Hossain**. [Contributors and project history](docs/PROJECT_HISTORY.md)
