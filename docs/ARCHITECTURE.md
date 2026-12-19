# Architecture

Parallel is a modular monolith with a separate local worker process sharing the same database. React/Vite renders the workspace; FastAPI exposes authenticated domain APIs. SQLAlchemy handles persistence and Alembic owns schema evolution. SQLite is the local default; PostgreSQL 16 is the shared-database CI target.

<p>
<picture>
  <source media="(max-width: 640px)" srcset="assets/readme/architecture-mobile.svg">
  <img src="assets/readme/architecture.svg" alt="The client calls the API. FastAPI and a separate polling worker share one migrated database. The worker launches a bounded subprocess for PDF extraction.">
</picture>
</p>

## Modules and boundaries

This container view groups code by process. Inside a process, the rows describe responsibilities. The API never has to find a particular worker or hold a request open until a plan completes. Both processes must point at the same migrated database. A stalled worker leaves work queued.

| Entry point | Input, authority and result |
| --- | --- |
| [App](../parallel-frontend/src/App.jsx) and [Dashboard](../parallel-frontend/src/pages/Dashboard.jsx) | The browser restores the session through `/me`. [Workspace panels](../parallel-frontend/src/components) poll scoped HTTP resources and send user decisions. The server checks each request. |
| [FastAPI composition](../backend/main.py) and [session checks](../backend/security.py) | `create_app` wires validation and [routers](../backend/api). `current_user` checks the cookie against a live session. `require_member` evaluates workspace access using the account ID. |
| [Collaboration](../backend/collaboration.py), [tasks](../backend/api/tasks.py) and [decisions](../backend/api/decisions.py) | `lock_workspace` updates the workspace revision to serialize mutations before checking the actor. `validate_dependencies` checks the graph. `revise` records the new decision version and source snapshots. |
| [Runs](../backend/api/agents.py) and [task approvals](../backend/api/actions.py) | `start` admits a member’s request. `create_run` writes the run, events and any children. `decide` records the owner’s response against the exact task payload. |
| [Worker](../backend/worker.py) and [orchestration](../backend/orchestration.py) | `main` rotates through queues. `run_once` claims a lease and saves a checked outcome or failure. `execute_approval` handles report publication. [`execute_once`](../backend/actions.py) separately revalidates a plan and commits tasks and a receipt. |
| [Storage](../backend/database.py), [models](../backend/models.py) and [migrations](../backend/migrations/versions) | Each process owns SQLAlchemy sessions. An operator runs [`upgrade_database`](../backend/migrate.py) before startup. [Composite keys](DATA_MODEL.md#relationship-map) keep parent, task and revision references inside a workspace. |
| [Document API](../backend/api/documents.py) and [ingestion](../backend/documents.py) | `upload` queues a member’s revision. `ingest_once` writes passages for the leased revision. [`extract_pdf`](../backend/pdf_extract.py) passes bytes through stdin to [an isolated parser](../backend/pdf_parser.py) and reads bounded page data. |
| Optional [repository sync](../backend/repositories.py) and [private authorization](../backend/github_app.py) | `sync_once` imports authorized read-only snapshots. Private reads additionally require a configured App, selected repository and current owner grant. `expire_workspace` invalidates expired access. |
| Optional [index and ranking](../backend/semantic.py) and [model answers](../backend/api/answers.py) | `index_once` stores versioned vectors. `hybrid` combines eligible results. Trained providers require configuration. An explicit model request uses bounded evidence and a citation allowlist. Neither path can approve a task. |

## Workspace authorization

```mermaid
sequenceDiagram
    participant Browser
    participant API
    participant Session as Session store
    participant DB as Workspace database
    Browser->>API: HttpOnly cookie and workspace request
    API->>Session: Verify JWT and live session digest
    Session-->>API: Authenticated immutable user ID
    alt Mutation
        API->>DB: Acquire workspace write lock
    end
    API->>DB: Verify current membership and required role
    alt Authorized
        API->>DB: Read or mutate workspace-scoped records
        API-->>Browser: Bounded result or committed outcome
    else Missing membership
        API-->>Browser: 404 without workspace disclosure
    end
```

Owners manage invitations/removal/ownership, authorize/revoke public repository reads, and approve publications/native task plans. All members can collaborate on tasks and decisions, retrieve sources, and request read-only local runs. Only the initiating member or owner can cancel a root run; only the original initiator retries failed work. Agent identities are stable capability identifiers, not membership roles. Source text, display names, URL parameters and model output never confer authority.

Read operations check membership before querying workspace resources. An already-authorized in-flight read may finish during removal; subsequent requests are denied. Frontend polling clears inaccessible state. A worker independently rechecks authority before saving an outcome or executing approved publication.

## Transaction and execution flow

Decision edits, supersession, invitation transitions, task updates and approvals acquire the same workspace lock and commit activity with the mutation. All resource IDs are scoped in queries; composite foreign keys back relationships where possible. Polymorphic source targets are resolved by application code under the lock.

For local runs, workers claim and finalize in separate transactions. They compute outside the lock and reject changed fingerprints or leases. For an approved task plan, the [executor](../backend/actions.py) recomputes the plan while holding the workspace lock. Report publication, message insertion, approval receipt and run completion share one transaction. Coordinator delegation has exactly two computational children; there is no distributed queue or arbitrary agent fan-out.

Polling remains the transport: approximately two seconds for workspace data, 1.5 seconds for run/approval views. The URL retains workspace and section on refresh while authorization is checked independently. Form drafts are kept separate from polling data. Source dialogs fetch current evidence; decision history retains cited snapshots.

## Data and time

[Data model](DATA_MODEL.md) describes decision/run provenance from `0004_intelligence` and the document/import/answer/action/heartbeat additions through `0018_sync_checkpoints`. Existing Phase 1B records and session validity are preserved. Decisions have full revisions; task history before/after this phase is represented by versions, current state and activity rather than a complete point-in-time task ledger. Briefing event time is distinct from retrieval time; live counts are not historical reconstruction.

## Deployment assumptions and tradeoffs

Development uses one backend, one worker and a database. The worker must be started explicitly; queued jobs survive its absence. Multiple workers are safe under database locks but do not imply a production queue service or measured scaling. SQLite serializes writers; PostgreSQL is the practical shared deployment option. Database backups, TLS, trusted ingress, shared rate limiting, monitoring, resource/retention policies and operational recovery remain deployment work.

Optional providers require separate installation/configuration and can incur cost. Public GitHub GETs were live-verified. Live model compatibility/quality, private GitHub authorization and production deployment are not verified. External writes remain unavailable; optional trained adapters are implemented with fixture-tested boundaries, not demonstrated semantic quality. See [Engineering decisions](ENGINEERING_DECISIONS.md) for why these boundaries were chosen.

## Connected knowledge and native actions

`documents.py` extracts bounded UTF-8 uploads through durable leases; `repositories.py` is a fixed-host public GET adapter and sync worker. `knowledge_sources.py` resolves native/document/import/revision evidence. Search remains SQL-based with a measured term-coverage filter, rather than a new vector/index service. `answers.py` validates schema/citation allowlists and revalidates saved evidence on every read. Optional provider latency runs outside workspace transactions.

Knowledge epochs conservatively invalidate derived run contexts, outcomes, publication previews and generated messages after document/import changes or revocation. Unavailable generated-message previews are redacted from decision source history. Human-authored native records remain authored data. No archive/history flag bypasses a document/connection revocation boundary.

`actions.py` separately executes exact native task-plan proposals; the legacy publish_report approval constraint remains unchanged. The worker recomputes the plan, compares context/payload/hash, verifies current ownership and initiating membership, then commits the complete task graph and resource receipt atomically. Local plan completion means computation completed; the proposed work is still To do. Worker health/readiness/backup behavior and scheduling limits are documented in [Operations](OPERATIONS.md).

## Evidence flow

![A member question retrieves current workspace sources. The answer stores identifiers and fingerprints, then rechecks the evidence before saving and on later reads.](assets/readme/knowledge-retrieval.svg)

[Open the data-flow diagram](assets/readme/knowledge-retrieval.svg) · [Ranking evaluation](RETRIEVAL_EVALUATION.md)

1. **Select eligible records.** [Search](../backend/api/intelligence.py) checks membership. [`retrieve`](../backend/retrieval.py) scopes the SQL branches by workspace and visibility. The default path requires an active import, a ready current revision of an unarchived document, or an eligible native record. A request for history cannot restore revoked access.
2. **Rank and select.** Coverage ranking takes up to 12 distinct query terms before stopword removal. A nonempty query with no remaining terms returns no hits. Candidates must match at least 60% of the remaining terms, rounded up. Each title match adds three points, each body match one, and a full title phrase match adds four. Ties sort by event time, kind and ID.
3. **Prepare the answer.** [`planned_evidence`](../backend/answers.py) can put explicitly blocked tasks or the last day’s activity ahead of lexical matches for specific questions. It deduplicates by reference and keeps at most eight items. The [answer route](../backend/api/answers.py) resolves each kind and ID, stores a fingerprint and commits the processing record. It quotes excerpts by default and abstains without evidence.
4. **Check again.** A configured model can interpret the excerpts on request. The API releases the transaction during generation, validates citation IDs and then rechecks membership and [source fingerprints](../backend/knowledge_sources.py). Changed evidence can fail the attempt. On reads, `answer_out` returns `evidence_unavailable` with empty claims and evidence if resolution fails. A valid reference cannot establish that an interpretation is true.

The search endpoint also offers legacy and focused lexical modes. The optional character index is untrained. Trained retrieval has its own configuration and consent rules. The [40-case evaluation](final-evaluation/pilot.json) measures ranking at five results, separately from the eight-item answer path.

## Pilot knowledge and authorization boundaries

New PDF passages use the same document/revision lifecycle plus nullable page numbers. The worker launches a resource-bounded parser subprocess; no new service is required. Optional retrieval-index jobs store provider/model/epoch and fingerprinted vectors in SQL, with explicit lexical fallback. The local character provider is character similarity rather than a trained model. Separately opt-in offline/OpenAI trained adapters bind artifacts/provider/model/epoch/fingerprints; their live quality remains unverified.

GitHub App device flow binds an expiring encrypted user grant to the current workspace owner and a verified selected repository/installation. Fixed-host authentication POSTs are separate from GET-only repository reads. Revalidation/expiry advances the existing knowledge epoch. Private refresh rotation is persisted before further network reads. A five-minute worker sync schedule and ten-minute authorization freshness window are explicit limits, not a remote webhook guarantee.

Agent issue triage remains inside the existing plan/research/delivery contracts; it proposes unfinished native tasks from stored open issue evidence. Separate issues acquire no inferred dependency. Exact approval/recomputation/receipt boundaries remain unchanged. Optional run reasoning reuses the cited-answer provider and cannot control the action executor. Shared HMAC request counters and rotating worker queues strengthen local operation without introducing distributed infrastructure.

## Phase 10–12 boundaries

See [trained intelligence and hardening](INTELLIGENCE_HARDENING.md) for exact limits, retention exceptions and live verification status. New migrations 0014–0018 are additive; they do not erase history or implicitly verify users. Back up original databases before operator-run migration.

```mermaid
flowchart LR
    Owner[Current owner and exact consent] --> Index[Versioned bounded index job]
    Index --> Worker[Separate worker and independent heartbeat]
    Worker --> Local[Offline safetensors subprocess]
    Worker --> External[Explicit opt-in embedding API]
    Local --> Vectors[(Epoch and source fingerprints)]
    External --> Vectors
    Search[Authorized filtered query] --> SQL[Live lexical eligibility]
    SQL --> Hybrid[Explicit semantic or hybrid mode]
    Vectors --> Hybrid
    Hybrid --> Check[Recheck membership and evidence]
    Check --> Answer[Cited answer or selected agent evidence]
    Hybrid --> Fallback[Fresh lexical fallback]
    Answer --> Inspect[Human source inspection]
```

```mermaid
sequenceDiagram
    participant Browser
    participant API
    participant DB
    participant Worker
    participant Outbox
    Browser->>API: Request recovery
    API->>DB: Queue known or unknown account request
    API-->>Browser: Same generic 202 response
    Worker->>DB: Serialize issuance on user row
    Worker->>DB: Store one-use expiring token hash
    Worker->>Outbox: Private local delivery only
    Browser->>API: Token and new password
    API->>DB: Lock user, consume token, revoke sessions
    API-->>Browser: Reset completed, sign in again
```

```mermaid
stateDiagram-v2
    [*] --> Review
    Review --> Preview: Owner chooses scope
    Preview --> Review: Revision changes or five minutes pass
    Preview --> Erasure: Signed exact plan and typed confirmation
    Erasure --> Receipt: Cancel jobs and erase scoped content
    Receipt --> Closed: Workspace closure selected
    Receipt --> [*]: Native history and audit exceptions retained
    Closed --> [*]: Normal access denied, owner audit route retained
```

## Product interface

The React state router retains workspace/section query parameters. A persistent desktop sidebar becomes a local horizontal section row on mobile. Shared native controls, light/dark tokens, bounded text-only message formatting, named live message log, focus-contained native dialogs and explicit account/retention navigation preserve the server contracts. See [design system](PRODUCT_DESIGN_SYSTEM.md), [screen inventory](PRODUCT_UI_AUDIT.md) and [regression evidence](PRODUCT_REGRESSION_QA.md). No frontend visibility or rendered model text grants permissions.

## Finalized local Compose profile — 9 November 2026

Compose now runs PostgreSQL 16, a nonroot API and a separate nonroot worker. API startup migrates after database health; `/ready` verifies the expected schema before the worker starts with the shared runtime mapping. It does not run competing worker migrations. The frontend remains a separate Vite process. The [real smoke](../scripts/compose_smoke.py) exercises persisted ingestion and delegated handoff completion. [Reproducibility](REPRODUCIBILITY.md) distinguishes dependency ordering from restart behavior. The supported OpenAPI schema excludes the disabled legacy catch-all: 61 paths/75 operations; disabled legacy and voice denial behavior remains intact. No schema change or backfill accompanies this release.
