"""Render the engineering guide's SVG sources using only the standard library."""

import argparse
import json
import math
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parents[1]
INK = "#14283f"
MUTED = "#40566e"
BLUE = "#174f90"
TEAL = "#00695e"
RED = "#a32e2a"
LINE = "#48637d"
RULE = "#bccbda"
PALE = "#f4f7fb"
SKY = "#ebf3ff"
MINT = "#e9f7f4"
WHITE = "#ffffff"

# Presentation attributes supply the light fallback. The same SVG can follow
# the embedding page's color scheme without duplicating labels or geometry.
DARK_COLORS = {
    INK: "#e6edf3",
    MUTED: "#b4c4d5",
    BLUE: "#8ac1ff",
    TEAL: "#6fdfc5",
    RED: "#ffa198",
    LINE: "#90a9c2",
    RULE: "#51667d",
    PALE: "#192332",
    SKY: "#112d4a",
    MINT: "#10332f",
    WHITE: "#101822",
    "#d4dee8": "#394858",
    "#fff3f1": "#412529",
}


class Figure:
    def __init__(self, width, height, title, description):
        self.width = width
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" '
            'font-family="Arial, Helvetica, sans-serif">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        ]
        self.box(0.5, 0.5, width - 1, height - 1, WHITE, "#d4dee8", 6)

    def box(self, x, y, w, h, fill=WHITE, stroke=LINE, radius=4, dash=False):
        dots = ' stroke-dasharray="5 4"' if dash else ""
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"{dots}/>'
        )

    def text(
        self, x, y, value, size=16, color=INK, bold=False, anchor="middle", mono=False
    ):
        font = ' font-family="Menlo, Consolas, monospace"' if mono else ""
        weight = 700 if bold else 400
        self.items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}"{font}>{escape(value)}</text>'
        )

    def line(self, points, color=LINE, width=1.6, dash=False, arrow=False):
        coords = " ".join(f"{x},{y}" for x, y in points)
        dots = ' stroke-dasharray="5 4"' if dash else ""
        self.items.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}"{dots}/>'
        )
        if arrow:
            (a, b), (x, y) = points[-2:]
            angle = math.degrees(math.atan2(y - b, x - a))
            self.items.append(
                f'<path d="M0 0L-9 -4.4V4.4Z" transform="translate({x} {y}) rotate({angle:g})" fill="{color}"/>'
            )

    def arrow(self, *points, **kwargs):
        self.line(points, arrow=True, **kwargs)

    def dot(self, x, y, r=5, color=INK):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def label(self, x, y, title, detail, color=BLUE):
        self.text(x, y, title, 17, color, True)
        self.text(x, y + 22, detail, 15, MUTED)

    def save(self, folder, name, narrow=False):
        target = folder / (name + ("-mobile" if narrow else "") + ".svg")
        drawing = "\n".join(self.items)
        rules = [
            f'[{prop}="{light}"] {{ {prop}: {dark} }}'
            for light, dark in DARK_COLORS.items()
            for prop in ("fill", "stroke")
            if f'{prop}="{light}"' in drawing
        ]
        style = ["<style>@media (prefers-color-scheme: dark) {", *rules, "}</style>"]
        target.write_text("\n".join([drawing, *style, "</svg>", ""]), encoding="utf-8")


def architecture(folder, narrow):
    f = Figure(
        360 if narrow else 838,
        668 if narrow else 564,
        "Parallel runtime containers",
        "The React client calls FastAPI. The API and a separate polling Python worker use the same SQL database. Optional integrations have dashed borders.",
    )
    x = 14 if narrow else 21
    w = 332 if narrow else 380
    c = x + w // 2
    f.box(x, 18, w, 72, SKY, BLUE)
    f.label(c, 47, "React client  /  Vite", "Workspace, evidence, runs and approvals")
    f.arrow((x + 27, 90), (x + 27, 134))
    f.text(x + 44, 117, "HTTP + JSON  ·  session cookie", 15, MUTED, anchor="start")

    def process(left, top, title, rows, optional, color):
        f.box(left, top, w, 193, PALE, LINE)
        f.text(left + 16, top + 29, title, 18, color, True, "start")
        f.line([(left, top + 43), (left + w, top + 43)], RULE, 1)
        for i, row in enumerate(rows):
            f.text(left + 16, top + 69 + 24 * i, row, 15, INK, anchor="start")
        f.box(left + 12, top + 132, w - 24, 46, WHITE, color, 3, True)
        f.text(left + w // 2, top + 161, optional, 15, color)

    process(
        x,
        135,
        "FastAPI  /  modular monolith",
        [
            "Validate input and live sessions",
            "Lock writes and check membership",
            "Tasks, decisions, search, runs, approvals",
        ],
        "Optional  ·  cited answers, embeddings",
        BLUE,
    )
    worker = 14 if narrow else 437
    top = 456 if narrow else 135
    process(
        worker,
        top,
        "Python worker  /  worker.py",
        [
            "Lease runs and ingest documents",
            "Check child results, context and authority",
            "Apply plans or publish reports",
        ],
        "Optional  ·  GitHub reads, index jobs",
        TEAL,
    )
    if not narrow:
        f.box(worker, 18, w, 72, MINT, TEAL)
        f.label(
            worker + w // 2,
            47,
            "PDF parser  /  subprocess",
            "Bounded extraction for PDF uploads",
            TEAL,
        )
        f.arrow((worker + 27, 135), (worker + 27, 91))
        f.text(
            worker + 44,
            117,
            "PDF bytes in  ·  page text out",
            15,
            MUTED,
            anchor="start",
        )
    db_y = 365 if narrow else 390
    db_w = f.width - 2 * x
    f.arrow((x + 27, 328), (x + 27, db_y - 1))
    f.text(
        x + 44,
        db_y - (13 if narrow else 25),
        "SQLAlchemy  ·  read and write",
        15,
        MUTED,
        anchor="start",
    )
    if narrow:
        f.arrow((worker + 27, 456), (worker + 27, 420))
        f.text(
            worker + 44,
            443,
            "SQLAlchemy  ·  claim and commit",
            15,
            MUTED,
            anchor="start",
        )
        f.box(x, 365, db_w, 54, INK, INK)
        f.text(180, 387, "SQLite or PostgreSQL", 16, WHITE, True)
        f.text(180, 407, "Shared schema  ·  Alembic migrations", 14, WHITE)
    else:
        f.arrow((worker + 27, 328), (worker + 27, 389))
        f.text(
            worker + 44,
            365,
            "SQLAlchemy  ·  poll, claim and commit",
            15,
            MUTED,
            anchor="start",
        )
        f.box(x, 390, db_w, 112, WHITE, LINE)
        f.box(x, 390, db_w, 40, INK, INK, 2)
        f.text(
            419,
            416,
            "Shared relational database    /    SQLite or PostgreSQL    /    Alembic migrations",
            16,
            WHITE,
            True,
        )
        for i, (label, items) in enumerate(
            [
                ("Workspace", "Members, tasks, decisions"),
                ("Knowledge", "Revisions, passages, imports"),
                ("Execution", "Runs, proposals, receipts"),
            ]
        ):
            cx = 153 + 266 * i
            f.text(cx, 456, label, 16, INK, True)
            f.text(cx, 481, items, 15, MUTED)
            if i:
                f.line([(cx - 133, 430), (cx - 133, 502)], RULE, 1)
        f.arrow((53, 534), (94, 534))
        f.text(106, 539, "Caller → dependency", 15, MUTED, anchor="start")
        f.box(330, 526, 32, 16, WHITE, LINE, 2, True)
        f.text(376, 539, "Opt-in adapter", 15, MUTED, anchor="start")
        f.box(592, 526, 32, 16, PALE, LINE, 2)
        f.text(638, 539, "Runtime boundary", 15, MUTED, anchor="start")
    f.save(folder, "architecture", narrow)


# Each lane represents one persisted plan. The join is a scheduling guard,
# independent of the number of available workers.
def orchestration(folder, narrow):
    f = Figure(
        360 if narrow else 838,
        640 if narrow else 384,
        "Local coordinator contracts",
        "Handoff joins Status and Dependencies. Delivery joins Plan and Research. Only a root can persist a proposal. Applying it requires separate owner approval.",
    )
    plans = [
        (
            "handoff",
            "status",
            "Task counts and decisions",
            "dependencies",
            "Blockers and ready work",
            "Handoff report",
            "Child facts and source IDs",
        ),
        (
            "delivery",
            "plan",
            "Explicit steps, up to five",
            "research",
            "Source excerpts or abstention",
            "Delivery report",
            "Plus a proposal if steps remain",
        ),
    ]
    for i, (root, a, ad, b, bd, outcome, detail) in enumerate(plans):
        color, tint = (BLUE, SKY) if i == 0 else (TEAL, MINT)

        def contract(x, y, w, h, name, what):
            f.box(x, y, w, h, tint, color)
            f.text(
                x + w / 2,
                y + 24,
                "local." + name + ".v1",
                14 if narrow else 15,
                color,
                True,
                mono=True,
            )
            f.text(x + w / 2, y + 46, what, 14 if narrow else 15, INK)

        if narrow:
            y = 14 + 312 * i
            contract(14, y, 332, 59, root, "Queued parent and two child runs")
            f.arrow((40, y + 59), (40, y + 84))
            f.line([(40, y + 85), (40, y + 186)], INK, 4)
            for off, name, desc in [(72, a, ad), (140, b, bd)]:
                contract(68, y + off, 224, 59, name, desc)
                f.arrow((42, y + off + 30), (67, y + off + 30))
                f.arrow((292, y + off + 30), (318, y + off + 30))
            f.line([(320, y + 85), (320, y + 186)], INK, 4)
            f.arrow((320, y + 186), (320, y + 232))
            f.text(180, y + 220, "Both complete · fingerprints match", 14, MUTED)
            f.box(14, y + 233, 332, 59, WHITE, color)
            f.label(180, y + 256, outcome, detail, color)
        else:
            y = 47 + 153 * i
            contract(18, y + 37, 193, 61, root, "Queued parent")
            f.arrow((211, y + 67), (244, y + 67))
            for x in (246, 546):
                f.line([(x, y + 21), (x, y + 114)], INK, 4)
            for off, name, desc in [(0, a, ad), (74, b, bd)]:
                contract(271, y + off, 250, 61, name, desc)
                f.arrow((248, y + off + 30), (270, y + off + 30))
                f.arrow((521, y + off + 30), (544, y + off + 30))
            f.arrow((548, y + 67), (570, y + 67))
            f.box(571, y + 37, 249, 61, WHITE, color)
            f.label(695, y + 62, outcome, detail, color)
    if not narrow:
        for x, heading in [
            (114, "Coordinator"),
            (396, "Child runs"),
            (695, "Saved parent outcome"),
        ]:
            f.text(x, 29, heading, 16, INK, True)
        f.text(
            419,
            366,
            "Each join requires two completed children with the parent’s context fingerprint.",
            16,
            MUTED,
        )
    f.save(folder, "intelligent-workflows", narrow)


def sequence(folder):
    f = Figure(
        838,
        1034,
        "Delivery with task approval, publication off",
        "The API commits parent and children together. The worker saves child outcomes and a pending proposal. The owner approves the digest. A later locked transaction creates tasks, dependencies and a receipt.",
    )
    xs = (95, 306, 531, 743)
    for x, title, detail in zip(
        xs,
        ["Owner", "FastAPI", "SQL database", "Worker"],
        ["React client", "Run and action API", "Shared state", "Python process"],
        strict=True,
    ):
        f.box(x - 82, 18, 164, 60, SKY if x < 500 else MINT, LINE)
        f.label(x, 42, title, detail, INK)
        # Break lifelines behind notes and fragment guards.
        gaps = {
            95: [(583, 615)],
            306: [(458, 490), (583, 615)],
            531: [
                (245, 273),
                (346, 378),
                (458, 490),
                (765, 797),
                (803, 835),
                (849, 878),
            ],
            743: [(346, 378), (458, 490), (765, 797), (803, 835)],
        }
        start = 78
        for top, bottom in gaps[x]:
            f.line([(x, start), (x, top)], LINE, 1.2, True)
            start = bottom
        f.line([(x, start), (x, 1010)], LINE, 1.2, True)

    def message(y, src, dst, label, reply=False):
        a, b = xs[src], xs[dst]
        f.text((a + b) / 2, y - 9, label, 15, INK)
        f.arrow((a, y), (b, y), dash=reply, color=TEAL if reply else BLUE)

    def note(x, y, w, caption):
        f.box(x - w / 2, y - 19, w, 32, PALE, RULE, 2)
        f.text(x, y + 2, caption, 15, MUTED)

    message(116, 0, 1, "POST runs · session")
    message(155, 1, 2, "Session → lock → member")
    message(194, 1, 2, "Commit parent + 2 children")
    message(225, 1, 0, "201 · queued", True)
    f.box(355, 245, 451, 197, "none", LINE, 0)
    f.box(355, 245, 63, 27, PALE, LINE, 0)
    f.text(386, 264, "loop", 15, INK, True)
    f.text(431, 264, "[each child, then eligible parent]", 15, INK, anchor="start")
    message(304, 3, 2, "Lock, snapshot, lease")
    message(336, 2, 3, "Claim committed", True)
    note(631, 365, 302, "Compute outside the transaction")
    message(410, 3, 2, "Recheck under lock")
    f.text(638, 431, "Commit outcome", 15, BLUE, True)
    note(
        418,
        477,
        702,
        "Parent commit includes the pending plan, context fingerprint, hash and expiry.",
    )
    message(532, 0, 1, "Poll proposals")
    message(532, 1, 2, "Check member, read plan")
    message(571, 1, 0, "Plan + payload hash", True)
    note(186, 602, 322, "Owner reviews tasks and prerequisites")
    message(653, 0, 1, "POST approve · hash")
    message(653, 1, 2, "Lock, check owner + hash")
    message(686, 2, 1, "Approved · committed", True)
    message(716, 1, 0, "Approved · no tasks yet", True)
    message(752, 3, 2, "Select, lock, refresh")
    note(585, 784, 452, "Check expiry, owner, requester and run state")
    note(585, 822, 452, "Recompute context, plan and hash under lock")
    f.box(322, 849, 483, 81, "none", LINE, 0)
    f.box(322, 849, 83, 27, PALE, LINE, 0)
    f.text(364, 868, "critical", 15, INK, True)
    f.text(419, 868, "[all guards pass]", 15, INK, anchor="start")
    message(901, 3, 2, "Insert tasks and edges")
    f.text(637, 922, "Commit with receipt", 15, BLUE, True)
    message(967, 0, 1, "Refresh workspace")
    message(967, 1, 2, "Check member, read results")
    message(1002, 1, 0, "Receipt + To do tasks", True)
    f.save(folder, "approval-sequence")


def lifecycle(folder):
    f = Figure(
        838,
        485,
        "Agent run lifecycle",
        "Claim moves a queued run to running. Only publishing a report waits for approval. Active states can fail or be cancelled. An explicit retry creates a separate row.",
    )
    f.box(18, 18, 802, 162, PALE, RULE, 12)
    f.text(36, 46, "Nonterminal states of one run", 16, MUTED, True, "start")

    def state(x, y, w, name, color=BLUE, fill=WHITE):
        f.box(x - w / 2, y, w, 46, fill, color, 15)
        f.text(x, y + 29, name, 15, color, True, mono=True)

    f.dot(46, 110, 7)
    f.arrow((54, 110), (79, 110))
    state(141, 87, 122, "queued")
    f.arrow((202, 110), (321, 110))
    f.text(262, 96, "60 s lease", 15, MUTED)
    state(387, 87, 130, "running")
    f.arrow((452, 110), (567, 110))
    f.text(510, 81, "Request", 15, MUTED)
    f.text(510, 99, "publication", 15, MUTED)
    state(686, 87, 236, "waiting_for_approval")
    f.arrow((387, 133), (387, 290))
    f.text(397, 212, "No publication", 15, MUTED, anchor="start")
    f.text(397, 231, "requested", 15, MUTED, anchor="start")
    f.arrow((686, 133), (686, 257), (454, 257), (454, 290))
    f.text(698, 212, "Message", 15, MUTED, anchor="start")
    f.text(698, 231, "committed", 15, MUTED, anchor="start")
    state(419, 291, 169, "completed", TEAL, MINT)
    f.arrow((120, 180), (120, 290))
    f.text(130, 212, "Check or execution", 15, MUTED, anchor="start")
    f.text(130, 231, "failure, lease expiry", 15, MUTED, anchor="start")
    state(120, 291, 132, "failed", RED, "#fff3f1")
    f.arrow((805, 180), (805, 314), (774, 314))
    state(695, 291, 154, "cancelled", MUTED, PALE)
    f.text(695, 363, "Cancel or reject publication", 15, MUTED)
    f.arrow((120, 337), (120, 406), dash=True)
    f.box(44, 407, 152, 51, WHITE, BLUE, 12, True)
    f.text(120, 438, "queued", 15, BLUE, True, mono=True)
    f.text(
        220,
        422,
        "Explicit retry creates a new row with retry_of_id.",
        16,
        INK,
        True,
        "start",
    )
    f.text(
        220,
        446,
        "Original initiator only, failed root, fewer than three attempts.",
        15,
        MUTED,
        anchor="start",
    )
    f.save(folder, "run-states")


def retrieval(folder):
    f = Figure(
        838,
        691,
        "Evidence flow for a workspace question",
        "Native records, current document passages and authorized imports feed SQL lexical retrieval. Every answer read rechecks the original source fingerprints.",
    )
    for x, title, detail in [
        (142, "Native records", "Tasks, decisions, messages"),
        (419, "Document revisions", "Worker → text passages"),
        (696, "Optional GitHub import", "Read-only → stored records"),
    ]:
        f.box(x - 124, 20, 248, 62, PALE, LINE)
        f.label(x, 45, title, detail, INK)
        f.arrow((x, 82), (x, 113))
    for y in (114, 159):
        f.line([(18, y), (820, y)], LINE, 2)
    f.text(
        419,
        142,
        "Workspace SQL   /   source IDs, revisions, availability and knowledge epoch",
        16,
        INK,
        True,
    )
    f.arrow((605, 159), (605, 205))
    f.text(622, 188, "Eligible records", 15, MUTED, anchor="start")
    f.box(18, 206, 301, 97, SKY, BLUE, 12)
    f.text(168, 232, "Question + session", 17, BLUE, True)
    f.text(168, 258, "Lock workspace, check member", 15)
    f.text(168, 281, "Authorize the question", 15)
    f.arrow((319, 255), (418, 255))
    f.text(368, 244, "Terms", 15, MUTED)
    f.box(419, 206, 401, 97, SKY, BLUE, 12)
    f.text(620, 232, "Default lexical retrieval", 17, BLUE, True)
    f.text(620, 258, "Filter in SQL, score title and body matches", 15)
    f.text(620, 281, "Merge explicit intents and deduplicate", 15)
    f.arrow((619, 303), (619, 355))
    f.text(638, 335, "Up to 8 references", 15, MUTED, anchor="start")
    f.box(419, 356, 401, 85, WHITE, LINE, 12)
    f.label(
        619,
        385,
        "Resolve kind + ID in this workspace",
        "Store references and fingerprints",
    )
    f.text(619, 428, "Commit references before generation", 15, MUTED)
    f.arrow((419, 399), (320, 399))
    f.text(369, 388, "Excerpts", 15, MUTED)
    f.box(18, 345, 301, 110, WHITE, LINE, 12)
    f.text(168, 372, "Quote sources or abstain", 17, INK, True)
    f.box(31, 386, 275, 56, MINT, TEAL, 4, True)
    f.text(168, 408, "Optional cited model answer", 15, TEAL, True)
    f.text(168, 428, "Check allowed citation IDs", 15, TEAL)
    f.arrow((168, 455), (168, 501))
    f.text(180, 484, "Claims", 15, MUTED, anchor="start")
    f.box(18, 502, 301, 89, SKY, BLUE, 12)
    f.label(168, 531, "Revalidate before saving", "Lock and recheck membership")
    f.text(168, 575, "Resolve and compare fingerprints", 15, MUTED)
    f.arrow((319, 546), (418, 546))
    f.text(368, 536, "Result", 15, MUTED)
    f.box(419, 502, 401, 89, WHITE, LINE, 12)
    f.label(
        619, 531, "Recheck evidence on every read", "Hide stale claims and evidence"
    )
    f.text(619, 575, "Return current citations or unavailable state", 15, MUTED)
    f.arrow((619, 591), (619, 621))
    f.box(419, 622, 401, 49, MINT, TEAL)
    f.text(619, 653, "Workspace answer and source inspection", 16, TEAL, True)
    f.text(25, 640, "Default path shown. Trained retrieval", 15, MUTED, anchor="start")
    f.text(25, 660, "requires separate configuration.", 15, MUTED, anchor="start")
    f.save(folder, "knowledge-retrieval")


def schema(folder):
    """Selected key paths. Repeated tables denote the same physical table."""
    f = Figure(
        838,
        1092,
        "Selected SQLAlchemy relationships",
        "Crow's feet mark many, circles mark optional, bars mark one. Task receipts are JSON. Publication approvals reference messages. Parent and retry references point to agent_runs.",
    )

    def table(x, y, w, name, fields):
        f.box(x, y, w, 39 + 22 * len(fields), WHITE, LINE)
        f.box(x, y, w, 31, INK, INK, 2)
        f.text(x + w / 2, y + 21, name, 14, WHITE, True, mono=True)
        for n, field in enumerate(fields):
            f.text(x + 11, y + 53 + 22 * n, field, 14, INK, anchor="start", mono=True)

    def cardinality(x, y, sign, kind):
        if kind == "many":
            f.line([(x, y - 8), (x + sign * 15, y), (x, y + 8)])
        else:
            f.line([(x + sign * 8, y - 8), (x + sign * 8, y + 8)])
        if kind == "one":
            f.line([(x + sign * 14, y - 8), (x + sign * 14, y + 8)])
        else:
            f.dot(x + sign * 21, y, 5, LINE)
            f.dot(x + sign * 21, y, 3.5, WHITE)

    def edge(a, b, y, left="one", right="many"):
        f.line([(a, y), (b, y)])
        cardinality(a, y, 1, left)
        cardinality(b, y, -1, right)

    def row(y, records):
        for (x, w), (title, fields) in zip(
            [(18, 205), (290, 258), (615, 205)], records, strict=True
        ):
            table(x, y, w, title, fields)

    def title(y, label):
        f.text(18, y, label, 17, BLUE, True, "start")

    title(30, "Membership and messages")
    row(
        46,
        [
            ("users", ["PK id"]),
            ("workspace_memberships", ["PK FK workspace_id", "PK FK user_id"]),
            ("workspaces", ["PK id", "FK owner_id"]),
        ],
    )
    edge(223, 290, 89)
    edge(548, 615, 89, "many", "one")
    row(
        146,
        [
            ("users", ["PK id"]),
            ("messages", ["PK id", "FK user_id, workspace_id"]),
            ("workspaces", ["PK id"]),
        ],
    )
    edge(223, 290, 188)
    edge(548, 615, 188, "many", "one")
    title(261, "Task graph, decision history and document passages")
    row(
        277,
        [
            ("workspaces", ["PK id"]),
            ("tasks", ["PK id", "FK workspace_id", "UQ workspace_id, id"]),
            (
                "task_dependencies",
                ["PK workspace_id", "PK task_id", "PK depends_on_id"],
            ),
        ],
    )
    edge(223, 290, 321)
    edge(548, 615, 326)
    edge(548, 615, 365)
    row(
        400,
        [
            ("decisions", ["PK id", "FK workspace_id"]),
            (
                "decision_revisions",
                ["PK decision_id, version", "FK workspace_id,", "   decision_id"],
            ),
            (
                "decision_sources",
                [
                    "PK workspace_id,",
                    "   decision_id,",
                    "   revision, kind,",
                    "   source_id",
                ],
            ),
        ],
    )
    edge(223, 290, 459)
    edge(548, 615, 459)
    row(
        546,
        [
            ("documents", ["PK id", "FK workspace_id"]),
            ("document_revisions", ["PK id", "FK workspace_id,", "   document_id"]),
            ("document_passages", ["PK id", "FK workspace_id,", "   revision_id"]),
        ],
    )
    edge(223, 290, 602)
    edge(548, 615, 602)
    title(682, "Run records and two independent approval paths")
    table(18, 700, 205, "workspaces", ["PK id"])
    table(
        290,
        700,
        258,
        "agent_runs",
        [
            "PK id",
            "FK workspace_id",
            "FK initiator_id",
            "FK parent_id ?",
            "FK retry_of_id ? UQ",
            "FK task_id ?",
        ],
    )
    table(615, 700, 205, "run_events", ["PK id", "FK workspace_id,", "   run_id"])
    edge(223, 290, 747)
    edge(548, 615, 747)
    table(18, 797, 205, "agent_runs", ["PK id", "FK workspace_id"])
    edge(223, 290, 819, "optional", "many")
    edge(223, 290, 850, "optional", "optional")
    table(
        615, 826, 205, "action_proposals", ["PK id", "FK run_id UQ", "   receipt JSON"]
    )
    edge(548, 615, 850, "one", "optional")
    row(
        946,
        [
            ("agent_runs", ["PK id"]),
            ("approvals", ["PK id", "FK run_id UQ", "FK message_id ? UQ"]),
            ("messages", ["PK id"]),
        ],
    )
    edge(223, 290, 989, "one", "optional")
    edge(548, 615, 989, "optional", "optional")
    f.text(
        419,
        1077,
        "Selected keys   ·   PK primary   /   FK foreign   /   UQ unique   /   ? nullable   ·   repeated names refer to one table",
        14,
        MUTED,
    )
    f.save(folder, "data-model")


def evaluation(folder, narrow):
    raw = json.loads((DOCS / "final-evaluation/pilot.json").read_text(encoding="utf-8"))
    metrics = [
        ("recall_at_5", "recall_at_5", "Macro recall@5", 40, BLUE),
        ("mrr", "rr", "MRR", 32, TEAL),
    ]
    f = Figure(
        360 if narrow else 838,
        404 if narrow else 256,
        "Frozen retrieval evaluation",
        "Scores from zero to one on the same 40 cases. Mean reciprocal rank includes only the 32 answerable cases. Values are rounded to three decimals.",
    )
    labels = [
        ("legacy", "Legacy"),
        ("coverage", "Coverage"),
        ("focused", "Focused"),
        ("hybrid", "Character hybrid"),
    ]
    for i, (key, case_key, label, n, color) in enumerate(metrics):
        x = 136 if narrow else 175 + i * 334
        length = 145 if narrow else 241
        top = 16 + i * 196 if narrow else 19
        step = 30 if narrow else 37
        end = top + 35 + 4 * step
        f.text(
            x if not narrow else 16,
            top + 16,
            label + f"   (n = {n})",
            16,
            color,
            True,
            "start",
        )
        if i == 0 and not narrow:
            f.text(20, top + 16, "Ranking", 16, MUTED, True, "start")
        for j in range(5):
            pos = x + j * length / 4
            f.line([(pos, top + 35), (pos, end)], RULE, 1)
            f.text(pos, end + 21, f"{j / 4:g}", 13 if narrow else 14, MUTED)
        f.line([(x, end), (x + length, end)], LINE, 1)
        for j, (method, title) in enumerate(labels):
            record = raw["methods"][method]
            vals = [c[case_key] for c in record["cases"] if c[case_key] is not None]
            if len(vals) != n or not math.isclose(mean(vals), record[key]):
                raise ValueError(f"Verify frozen metric {method}/{key}")
            score = mean(vals)
            y = top + 35 + step * (j + 0.5)
            selected = method == "coverage"
            if narrow or i == 0:
                f.text(
                    15 if narrow else 20,
                    y + 5,
                    title,
                    14 if narrow else 16,
                    INK,
                    selected,
                    "start",
                )
            f.line([(x, y), (x + length * score, y)], color, 2)
            f.dot(round(x + length * score, 3), y, 5.5, color)
            if selected:
                f.dot(round(x + length * score, 3), y, 2, WHITE)
            f.text(
                x + length + (61 if narrow else 69),
                y + 5,
                f"{score:.3f}",
                15,
                INK,
                selected,
                "end",
                True,
            )
    f.save(folder, "retrieval-evaluation", narrow)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    folder = parser.parse_args().output
    folder.mkdir(exist_ok=True, parents=True)
    for narrow in [False, True]:
        architecture(folder, narrow)
        orchestration(folder, narrow)
        evaluation(folder, narrow)
    for draw in (sequence, schema, lifecycle, retrieval):
        draw(folder)


if __name__ == "__main__":
    main()
