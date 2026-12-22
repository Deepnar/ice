# CLAUDE.md

Guidance for Claude Code (claude.ai/code) working in this repository.

**Loaded into every session — so it costs context on every prompt, and holds
only what is (a) true of the system as built and (b) not written anywhere a
session reads naturally.** Everything else is a pointer: where a rule's evidence
lives in another doc, that doc owns it and this file keeps the imperative.

⚠ **It rots the most expensively of anything here**, because a stale line is
believed by every future session. It was once found describing Celery, Redis, a
384-dim encoder and a 25-logit head — all long deleted. Item (5) on the
deletion-sweep checklist in [docs/CLEANUP.md](docs/CLEANUP.md).

**⚑ Keeping it true is a standing job, and changing it is USER-GATED.** When a
session touches a subsystem this file describes, **verify the claim here against
the code** — same sweep as any other doc. But **ask before editing CLAUDE.md**,
every time, even for a one-word correction: it is loaded into every session, so
an edit changes how all future sessions behave, and a rule quietly dropped here
is gone everywhere. *(That is not hypothetical: the `942d5a9` shrink compared a
rule against its ROADMAP twin **by heading rather than by text** and deleted a
clause the twin never had. Report what you found and what you propose; wait.)*

## What ICE is

Local-first AI memory middleware, and a research project. A **FastAPI proxy**
(`src/api/main.py`) sits between an OpenAI-compatible frontend and **Ollama**;
every `POST /v1/chat/completions` is classified, given retrieved memory, routed,
streamed, then processed into the memory store asynchronously. The same store is
reachable through **ICE-as-MCP** (`src/mcp/server.py`).

Guiding principle in the code: **"memory is earned"** — a turn is stored
losslessly only if dense enough (`lossless_flag` / `inject_raw`, set by the
post-flight evaluator); otherwise the background model summarises it.

Why it exists, what it is *not*, and the design principles: [docs/VISION.md](docs/VISION.md).
Experiment results live in `experiments/*/results*/` as `.md` summaries.

### ⚑ THREE REPOS (split 2026-12-22) — know which one a change belongs in

| Repo, folder | Holds | Work there |
|---|---|---|
| **`ice-research`**, `~/Programs/ice` (this one) | the papers, every experiment, ICE v1–v3 as evaluated, the roadmap for all three | papers, results, records. `src/` is frozen as measured |
| **`lsrep`**, `~/Programs/lsrep` | the test as a package anyone can run on their own memory | the test itself |
| **`ice-server`**, `~/Programs/ice-server` (private) | ICE people install: server now, chat and terminal apps later | **every change to ICE from here on** |

Why: a visitor who wants the test, or the product, should not meet the experiments; and the evaluated code must stay as it was measured.
`ice-server` is renamed `ice` when arXiv v2 is up, not before: v1 prints `github.com/Deepnar/ice`, and any repo taking that name ends
the redirect. Detail and state: ROADMAP R1–R3 and [docs/specs/R3_server_design.md](docs/specs/R3_server_design.md).

### ⚑ WHICH VERSION YOU ARE WORKING ON — say it, every time

| | what it is |
|---|---|
| **v1** | the paper's Exp 0 and Exp 1 — the immature system. Historical only. |
| **v2** | the paper's mature run and the ablations. Frozen at tag `v2-paper-eval`; `docs/ICE_Architecture[real_v2].md` describes it and is **never updated**. Every number in the paper is v2. |
| **v3** | **what `main` is now, and what you are working on.** |

**Name the version whenever a number or a behaviour is discussed** — v2 and v3
numbers are not comparable and nothing in the output says which you hold. A v3
change that removes something v2 shipped is a decision, not a regression, and
needs the same gate as any other production change.

## Start here

**⚑ READ AT THE START — the session file in full, TRAPS by its titles:**

| Read | What it is |
|---|---|
| [docs/SESSION.md](docs/SESSION.md) | **In full.** This session's live task list and findings. Gitignored; at the end MOVED to `logs/session-notes/SESSION-<date>.md`. Start one if it is absent. |
| [docs/TRAPS.md](docs/TRAPS.md) | **Titles first, never the whole file** (~2,800 lines): `grep -n '^### ' docs/TRAPS.md`, then read in full every entry whose title touches the subsystem or kind of work at hand, and re-check the titles before a long run or a commit. Mistakes this project has actually made — failure *shapes*, so you recognise one from inside it. Add to it the same session something bites. |

**⚑ CONSULT, NEVER READ WHOLE.** These are reference works, not reading. Opening
one end-to-end burns the context the actual work needs:

| Doc | Read only… |
|---|---|
| [docs/ROADMAP.md](docs/ROADMAP.md) | **the item you are working**, plus its `Assumes` chain. It is the queue and the only queue; its "How to use this file" and "HOW TO EXECUTE" blocks carry the rules and current position. Check items off there. |
| [docs/ROADMAP_DONE.md](docs/ROADMAP_DONE.md) | the record for one finished item — what shipped, and **what that entry got wrong about its own subject**. Every stub links here. |
| [docs/ICE_Architecture.md](docs/ICE_Architecture.md) | the section for the subsystem you are touching. Authoritative design reference. **Where any doc conflicts with code, code wins.** |
| [docs/FEATURE_INVENTORY.md](docs/FEATURE_INVENTORY.md) | the row for one feature — its `file:line`, controlling setting, that setting's **default**, and whether it is **ON by default**. |
| [docs/specs/](docs/specs/) | the spec for your item **and its `Assumes decided specs:` chain**, before coding. Obey [specs/README.md](docs/specs/README.md) rules 11–12 — USER-REQUIRED steps, and the divergence protocol: code↔spec mismatch ⇒ stop, re-ground, fix the spec first, never improvise past it. |
| [docs/PROVENANCE.md](docs/PROVENANCE.md) | the entry for the run you are questioning. It owns what was *done* — models, corpora, run parameters — and states its own standing rule: follow it when a run produces an artifact. |
| [docs/CLEANUP.md](docs/CLEANUP.md) | the deletion-sweep checklist, or the move/rename ledger. |
| [docs/VISION.md](docs/VISION.md) | why ICE exists, what it deliberately is **not**, and the design principles. Stable — check it before assuming a capability is in scope. |
| [docs/MODELS.md](docs/MODELS.md) | the row for one model — every local, cloud and vLLM/AWQ model, which job each does, and the 23.5 GB VRAM ceiling. Consult before picking a model or planning a run. |

**⚑ CHECK [FEATURE_INVENTORY.md](docs/FEATURE_INVENTORY.md) BEFORE CLAIMING THE
SYSTEM DOES SOMETHING — AND BEFORE BUILDING IT.** Its `On by default?` and
`DEAD OR INERT` columns are the load-bearing parts: a capability has been
rebuilt because nobody knew it existed, and inert paths have been credited with
measurements. **Update it in the same session as anything that adds, removes or
re-gates a feature.** Code wins over it, always.

`docs/ICE_Architecture[real_v2].md` is the **frozen** technical report for the
system as evaluated in the paper (git tag `v2-paper-eval`) — never update it to
match current code; its known inaccuracies are part of the historical record.
Superseded docs live in `docs/outdated/` and are never edited.

Code comments across `src/` often explain *why* something is the way it is.
Neither docs nor comments are guaranteed current — verify against the code.

> **Maintainer note:** some working files at the repo root and under `docs/` are
> **gitignored on purpose** (personal planning, publishing strategy). Read them
> for context if present; never commit them, never quote them into tracked files.

## Standing rules

### THE PRODUCT NOW, MEASURED AS BEFORE (2026-12-22; until then: RESEARCH FIRST)

**The research is finished; ICE is being made into something people use.** During the research it only had to work, so that it could be
measured. Now the same ICE has to become fast, light, reliable and pleasant: **same features, better made. Nothing is cut to get there.**

- **Speed, caching, memory use, install size and the first five minutes of use are the work now**, not an afterthought. It is done in
  `ice-server`; `src/` here stays as measured.
- **A change is still kept on a measurement, not a belief:** time or size before and after, and LSREP before and after for anything that can
  change what is recalled or answered. Faster and worse is not better.

**⚑ Be certain the measurement is CORRECT before believing it.** Four questions,
each of which has caught a wrong number in this repo:

- **Is everything there?** Did the harness call what the real path calls? A
  scorer skipping the budget setter measures something — just not ICE.
- **Would this number look the same if the thing under test were broken?** A
  presence-based score answers *"is the expected thing in there"*, never *"is
  what is there any good"*.
- **Can the metric even SEE the subsystem?** Recall credited only episodic
  fragments for months while four other legs returned thousands
  ([TRAPS #32](docs/TRAPS.md)).
- **⚑ Did I QUERY the running system, or reason about the code?** Reasoning
  forward produces conclusions that feel verified and are not — four wrong ones
  in one session, each disproved by a query taking seconds
  ([TRAPS #23](docs/TRAPS.md)).

**Change the instrument one part at a time, and prove each part TWICE** — once
in isolation, once through the path production takes. **A long run started on an
unverified change does not fail; it returns a number, and the number is wrong.**

**Nothing may be skipped and no result is exempt.** Where something cannot be
measured yet, say so **in the number's own words** — "off-production",
"unconfirmed", "inert on this corpus" — rather than letting it read as clean.

**Neither long nor short experiments are virtuous.** Size the run to the
question and compute what it can resolve *before* starting. **There is no hurry
and no room for waste**: being unhurried is what makes re-checking affordable,
not permission to re-derive what is already written down.

Worked evidence: [PROVENANCE.md](docs/PROVENANCE.md) 2026-08-12 onward, and
TRAPS #20–23, #32–35. Every finding that survived scrutiny came from reading
actual output.

### Name the item, then SAY WHAT IT IS — every time (2026-08-13)

**A bare roadmap id is not a reference, it is a lookup the user has to perform.**
There are 56 open items; nobody holds them in their head, and the person reading
your message has been away from the queue longer than you have.

So every mention of a roadmap item, spec, TRAPS entry or setting carries **its
number AND a one-line plain explanation with a concrete example** — every time
it appears, including the second and third time in the same message. Repetition
here is not clutter; it is the only thing that makes the id mean anything.

> ❌ "G44 is next, then G45."
> ✅ "**G44** — codex subjects are not real entities: the store holds nodes
>    literally named `8` and `3`, typed as *person*, which nothing can ever look
>    up. Then **G45** — the relation vocabulary is a closed 197-word list, so a
>    true fact like `i --didnt_get--> csi` is thrown away for using a word that
>    is not on it."

The example is the load-bearing part. "G44 (entity quality)" is still a lookup;
`nodes named 8, typed as person` is recognisable a week later.

### Ask before changing production code (2026-08-03)

The user's instruction, after stopping a session mid-flight: *"if doing anything
to the production code ask always."* Investigation, measurement, scratch scripts
and reading are free — **changing `src/` is not.** Before touching production
code: say what you intend to change, why, and what it affects, **in plain
language they can act on** — mechanism in short sentences, what it is NOT, then
the decision. Then wait. Docs, tests and scratch work do not need the gate.

This is not ceremony: the alternative failure mode is real — an evaluation turns
into a half-migration, and a benchmark session ships code nobody agreed to.

Same rule from the other side: **analysis is not a decision.** The user has said
*"I understood what you said, but not the decision from it."* End with "do X",
not "X is worth considering".

### Check where a signal LANDS, not just that it exists (2026-07-27)

ICE computes a lot of signals. A signal can be trained, accurate, stored on
every result — and still change nothing, because it is wired to a decision that
was already made. Three were found in that state on one day.

**When a new classifier label or score is added, trace it to the decision it
changes and measure the delta with it on vs off.** "It's wired up" is not the
test; "turning it off changes N decisions" is. Beware especially that **a signal
which is a subset of another signal cannot improve that signal's own decision**.

Worked examples and the measurements behind them: `ICE_Architecture.md` §2.2 and
§2.4. Corollary on deletions: when a measurement says a designed hook or seam is
not paying off, **that is evidence, not permission — ask the user first.**

### No decision may depend on HOW a thing is written (2026-07-28)

A rule keyed on punctuation, word order, or a fixed vocabulary is a **bet on
writing convention**, and it is the measured reason Codex underperformed. ICE
was validated on corpora that all share one convention ("people typing at a
chatbot"), so the bets never looked broken.

**The goal is INVARIANCE, not personalization.** We have no idea how any given
user writes and no corpus can tell us. The requirement is that the same intent,
written any way, yields the same decision.

**The test that works** holds meaning fixed and varies only form: write one
prompt several ways (± question mark, "ok so"/"like" prefixes, interrogative
buried, lowercase, typos, terse vs rambling) and measure the **decision-flip
rate**. A rule that flips is measuring typography. **Apply it to the replacement
too** — the trained head is not automatically the fix. Parsers that RESOLVE a
value (a date → a datetime) may stay; lexicons that INFER INTENT must pass
invariance.

The measurements, and why firing-rate-by-source is a smell detector rather than
an acceptance test: `ICE_Architecture.md` §2.6. Roadmap **G28** is the systematic
sweep and owns the style-variant probe set; **D8** is the worked deletion protocol.

### A silent fallback hides an outage (2026-08-03)

When a component substitutes a default for a real answer, **it emits at WARNING
with the reason — every time, not on first occurrence.** A fallback that fires
on 100% of calls is not resilience, it is an outage wearing resilience as a
costume. Check the *rate* before shipping any new warning, and when a subsystem
produces plausible-but-thin output, verify the model was actually called before
tuning anything about it. Worked example and corollaries: **TRAPS #11**.

### Keep a live session file (2026-08-17)

Start `docs/SESSION.md` (gitignored) at the beginning of every session and update
it **as things happen** — a short task list plus findings recorded at the moment
they land, including mistakes made. It grows and shrinks.

**Moved at the end, never deleted** (maintainer, 2026-12-06): moved whole to `logs/session-notes/SESSION-<YYYY-MM-DD>.md`
(gitignored, dated by the session's start) and `docs/SESSION.md` starts empty, so
it carries nothing between sessions as working state. The dated file is an
archive to look things up in, not a queue and not a home: an item with no home in
ROADMAP / PROVENANCE / TRAPS / FEATURE_INVENTORY / CLEANUP means **the
propagation is unfinished**, not that it should stay there.

It is **not** the roadmap. It exists because long sessions
outrun what either party can hold in their head — and because a finished
investigation left at the top of the list makes the next step invisible, which is
the exact failure it is meant to prevent.

### Boy-scout cleanup (2026-07-10)

Every implementation session leaves the files it touches cleaner than it found
them. Rules and the ledger: [docs/CLEANUP.md](docs/CLEANUP.md) — the short form
is touched-files only (never a repo-wide reformat), imports sorted and unused
dropped, dead code and lying comments fixed in place, one-off scripts *moved*
(never deleted) to `scripts/oneoff/`, and every move logged.

### Git, commits, and the public repo

**Work only on `main`, unless the maintainer explicitly says otherwise** — no task
branches on a session's own initiative; an authorised branch and its worktree are named in
ROADMAP's CURRENT POSITION. The experiment-phase push freeze was **lifted by the
maintainer on 2026-12-21** (experiments finished): push `main` normally.

**⚑ THE REPO IS PUBLIC** (`origin` → `github.com/Deepnar/ice-research`) — **every push is
a publication.** Pushing during normal development is pre-authorized. The commit
format and granularity rule, the experiment-phase push freeze, the
never-commit-personal-content rules, the USER-GATED private-detail gate, history
rewrite verification and the README/paper-link contract all live in the
**`ice-git` skill** — **load it before writing a commit message, before pushing,
and before rewriting history.**

### Ending a piece of work

When a piece of work finishes, update ROADMAP, PROVENANCE, TRAPS, FEATURE_INVENTORY,
ICE_Architecture, MODELS, CLEANUP and README in the same session; the checklist is in
the **`ice-session-closeout` skill**. There is no handoff file (maintainer, 2026-12-21):
the roadmap's CURRENT POSITION and `docs/SESSION.md` carry where things stand.

## Commands

Package/deps are managed with **uv** (Python 3.11.9, pinned in `.python-version`).
Always run project code through `uv run`, **from the repo root** (model paths and
`.env` resolve relative to it — see TRAPS #10).

**⚠ Commands handed to the maintainer run in their interactive zsh, where `grep` is
`rg`, `cat` is `bat` and `ls` is `eza`.** grep's flags break there: `grep -E -- …` in a
`--only "$(…)"` list made ripgrep error, the list came out empty and the runner started
nothing (2026-11-25). In any command meant to be pasted, write `command grep` /
`command cat` / `command ls`. The agent's own Bash tool is not affected.

```bash
# To install and run ICE, use the `ice-server` repo. Here, start it from source (a new, empty database: README, "Running
# the evaluated ICE from source" — the migrations fail on an empty one).
docker compose -f docker/docker-compose.yml up -d
uv run uvicorn src.api.main:app --host 0.0.0.0 --port 8000

# Database migrations (SQLAlchemy sync + Alembic; postgres+psycopg on localhost:5432/ice_db)
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "message"   # ⚠ read every generated migration — TRAPS #14
```

There is **no Celery, no Redis and no separate worker process**: C7 replaced
them with an in-process maintenance runtime that the proxy owns. Background
model mode is `shared` by default (the same Ollama server, with the small
background model `background_model_name`, default `gemma4:e4b`); `dedicated`
starts a separate vLLM on :8002 and is a manual, power-user path.

### Tests

Tests in `tests/` are **standalone scripts, not a pytest suite** — they
`sys.path.insert` the repo root and run directly against a live Postgres. The
exception is `tests/smoke/` and a few `test_*_freeze`/`invariants` files, which
are pytest.

```bash
uv run python tests/test_retrieval.py                 # a behavioural suite
uv run --no-sync pytest tests/smoke -q -m quick       # per commit: ICE code, no DB (~20 s)
uv run --no-sync pytest tests/smoke -q -m "research and not db"   # when research tooling changed
uv run --no-sync python tests/support/disposable_database.py -m pytest tests/smoke -q
                                                      # full rails (~18 min): before long runs and pushes
```

`tests/smoke/conftest.py` tags every test `quick` / `research` / `db`
automatically. Run the group the change touches, not the full suite after every
step; a plain `pytest tests/smoke` without the disposable database errors on the
`db` group by design.

They need docker up, and for pipeline tests Ollama running. No lint config;
match existing style. **Suites leak rows and the residue fails a *different*
suite later — TRAPS #6, #15, #16.** Check the store before debugging a strange
scoping or retrieval failure.

## Code map

Where things live. (How they *work* is `ICE_Architecture.md`'s job — kept as
pointers here so this section cannot rot into a description of a deleted system,
which is exactly what happened to its predecessor.)

| Path | Holds |
|---|---|
| `src/api/main.py` | The request lifecycle: classify → decide → retrieve → assemble → route → stream → post-flight. |
| `src/api/config.py` | **Pydantic Settings**, loaded from `.env` — every tunable value (G9 consolidated ~160 of them here). The DB URL is duplicated in `alembic.ini`. |
| `src/api/prompt_assembler.py` | Builds the system prompt from retrieved fragments, slots, bookmarks, summaries. |
| `src/api/memory_decision.py` | B2 — the one place the retrieve/don't-retrieve decision is made. |
| `src/api/routers/` | `memory_slots.py`, `user_control.py`, `adapter.py` — thin adapters over `src/services/`. |
| `src/classifier/` | The MLP head over a frozen `Qwen/Qwen3-Embedding-0.6B` encoder at native 1024 dim. Schema v2: **27 logits — 11 topic + 12 intent (multi-label sigmoid) + 4 independent context sigmoids**. Live checkpoint in `settings.classifier_model_path`; schema in `data/labeled/label_schema.json`. |
| `src/retrieval/orchestrator.py` | The hybrid retrieval legs, RRF fusion, scoping, budgeting. Leg weights live in `src/retrieval/leg_weights.py` + settings. |
| `src/memory/models.py` | Every ORM model, one file. `EpisodicMemory` (+pgvector), `CodexFact*` (the codex: verified fact sentences, their sources and entity links), `CodexEntity`/`CodexEdge` (entities; edges now only for the code graph), `ProceduralMemory`, `ContextCluster`, `MemorySlot`, documents, plus operational tables. DB is **pgvector** (`pgvector/pgvector:pg16`). |
| `src/workers/runtime.py` | The in-process maintenance runtime. **`JOBS` is the source of truth for what runs and how often** — register a new background job there. |
| `src/memory/facts.py` | The codex (CODEX_V4): fact writer, entity resolution, same/replaces/both-true reconciliation, deletion/forget plans. Read side is `_facts_leg` in the orchestrator. |
| `src/workers/` | The jobs themselves: `post_flight` → `fact_extractor` / `procedural_extractor`; periodic `clustering`, `decay`, `reflection`, `batch_summarizer`, `maintenance_agent`, `fine_tune`. |
| `src/services/` | HTTP-free service layer shared by the REST routers and the MCP server. |
| `src/mcp/server.py` | ICE-as-MCP (`ice-mcp`), with its own headless boot path. |
| `src/paths.py` | Anchors every model/data path (G31); `ICE_HOME` overrides. |

Logging is **structlog** (`ice.*` loggers), consistent with the no-silent-failure
principle: surface what the system decided, don't swallow it. Trained artifacts
(`models/`), datasets (`data/`) and `scripts/` are versioned; classifier
checkpoints are suffixed by version/fine-tune generation, and `config.py` is
updated when one is promoted.
