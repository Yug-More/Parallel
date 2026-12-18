<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/wordmark-dark.png">
    <img src="docs/assets/readme/wordmark-light.png" width="230" alt="Parallel">
  </picture>
  <p><strong>From project evidence to owner-approved action.</strong></p>
  <p>A persistent workspace for conversations, tasks and source-linked decisions, with bounded local agents and explicit human approval of native actions.</p>
  <p><a href="#product-walkthrough">Walkthrough</a> · <a href="#architecture">Architecture</a> · <a href="#evaluation">Evaluation</a> · <a href="#quick-start">Setup</a></p>
</div>

## Product walkthrough

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/screenshots/product/workspace.png">
  <img src="docs/assets/readme/walkthrough.gif" alt="Synthetic release workspace walkthrough showing a question, source evidence, a local coordinator, owner approval and a task-creation receipt">
</picture>

*A synthetic release review in Parallel. Inspect the evidence, run the delivery coordinator, then approve the exact plan. The worker creates two To do tasks and records the receipt.* [Full-size animation](docs/assets/readme/walkthrough.gif) · [Static overview](docs/screenshots/product/workspace.png) · [Capture procedure](docs/README_PRESENTATION.md)

## Core capabilities

- **Keep project state together.** Members share conversations, versioned tasks and prerequisites. Decisions retain rationale, sources and correction history.
- **Find inspectable context.** Permission-aware lexical search retrieves source excerpts. Open a citation to inspect the underlying record. Documents and opt-in read-only GitHub imports have revocable access.
- **Coordinate bounded work.** Six deterministic local agent contracts analyze status, dependencies, handoffs, plans, research and delivery. Persistent runs expose child outcomes, attempts and failures.
- **Approve precise effects.** Owners review exact task plans or report publications. The worker rechecks authority and context before committing an atomic receipt. Created tasks start To do.

![Executed task plan with two To do tasks, a prerequisite, linked evidence and a saved execution receipt](docs/assets/readme/executed-plan.png)

## Competition recognition

| Event | Historical recognition |
| --- | --- |
| Scoop AI Hackathon Silicon Valley Bowl | **Second place** · [Published results](https://neonewstoday.com/ai/neo-and-spoonos-announce-winners-of-scoop-ai-hackathon-silicon-valley-bowl/) |
| Meet the Vibes · TRAE Friends @ Silicon Valley | **First place / Grand Prize** · [Team announcement](https://www.linkedin.com/posts/paralleldev_ai-startup-parallel-activity-7405709912682463232-4XuK) · [Organizer](https://www.linkedin.com/company/ainovoco/) |
| Continual Learning Hackathon | **Composio Best of Use** and **Best Voice agent using Plivo** · [Devpost](https://devpost.com/software/parallel) |

Four award results across three events. These recognize earlier team prototypes. [History and evidence](docs/PROJECT_HISTORY.md)

## Architecture

![React calls the authorized FastAPI modular monolith. Collaboration, knowledge and run controls share SQLAlchemy persistence with a separate leased worker. Optional adapters are opt-in.](docs/assets/readme/architecture.svg)

React/Vite and FastAPI form a modular monolith backed by SQLAlchemy and Alembic. A separate worker shares the migrated SQLite or PostgreSQL database. Live sessions and workspace membership gate access. Optional model and embedding adapters require separate configuration. External writes, shell execution and voice/SMS are unavailable.

[Architecture](docs/ARCHITECTURE.md) · [Agent contracts](docs/AGENT_ORCHESTRATION.md) · [Security](docs/SECURITY.md)

## Evaluation

| Measure | Recorded result |
| --- | --- |
| Default lexical macro recall@5 | 90% across 40 cases |
| Mean reciprocal rank | 0.818 across 32 answerable queries |
| Returned-result precision / strict precision@5 | 0.773 / 0.170 |
| Backend / Chromium verification | 215 tests / 16 journeys passed |

The frozen holdout contains 32 answerable queries and eight empty-result checks. Developers labeled the cases offline to measure retrieval. Vocabulary and ambiguity remain limitations. Engineering validation also exercised PostgreSQL concurrency, migrations and restore, plus a Docker Compose smoke test. [Methodology and baselines](docs/RETRIEVAL_EVALUATION.md) · [Raw holdout](docs/final-evaluation/pilot.json) · [Validation report](docs/FINAL_VALIDATION_REPORT.md)

## Quick start

Use Python 3.12 or 3.13 and Node 22.12+. No paid provider is required.

```bash
git clone https://github.com/Yug-More/Parallel.git
cd Parallel/backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -c 'import secrets; print("SECRET_KEY", secrets.token_urlsafe(48), sep="=")' >> .env
python migrate.py
uvicorn main:app --host 127.0.0.1 --port 8000
```

In two more terminals, starting from the parent of the checkout:

```bash
cd Parallel/backend
source .venv/bin/activate
python worker.py
```

```bash
cd Parallel/parallel-frontend
npm ci
npm run dev
```

Open [localhost:5174](http://localhost:5174), register and create a workspace. Keep the API and worker running with the same configuration. For existing databases, back up and verify restoration before migrating. [Setup, Docker and troubleshooting](docs/DEVELOPMENT.md) · [Compose procedure](docs/REPRODUCIBILITY.md)

## Explore the engineering

[Product walkthrough](docs/PRODUCT_DOCUMENTATION.md) · [Data model](docs/DATA_MODEL.md) · [Testing and validation](docs/FINAL_VALIDATION_REPORT.md) · [Limitations](docs/EXTERNAL_VALIDATION_CHECKLIST.md) · [Roadmap](docs/DEVELOPMENT_ROADMAP.md)

Parallel began as a team hackathon project. Historical contributors include **Yug Amol More, Sean Aminov, Severin Spagnola and Nayab Hossain**. [Attribution and scope](docs/PROJECT_HISTORY.md)
