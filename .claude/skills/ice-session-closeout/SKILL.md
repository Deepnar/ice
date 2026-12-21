---
name: ice-session-closeout
description: How to FINISH a piece of ICE work — the propagation checklist (ROADMAP, PROVENANCE, TRAPS, FEATURE_INVENTORY, ICE_Architecture, MODELS, CLEANUP, README) and what happens to docs/SESSION.md. Load when a piece of work finishes, when asked to close out or wrap up, or when context is running out.
---

# ICE — finishing a piece of work

**There is no handoff file** (maintainer, 2026-12-21). Where things stand lives in two
places only: the roadmap's **CURRENT POSITION** (the queue, tracked) and
`docs/SESSION.md` (this session's live list, gitignored). When work finishes, the
records below are updated in the same session; that is what makes the next session
able to pick up.

**If work is outstanding, say so in chat and let the user decide**; never write an
unfinished job up as finished. Stating what is unfinished, plainly and specifically,
is worth more than a tidy summary of what is not.

## The propagation checklist — every row, when the work finishes

An item with no home means **the propagation is unfinished**, not that it can
stay in the session file. Tick or write "n/a".

- [ ] **`docs/ROADMAP.md`** — CURRENT POSITION says where things stand; items checked off; new items opened; superseded
      claims corrected **in place, above the stale text**
- [ ] **`docs/PROVENANCE.md`** — every run that produced an artifact, with its
      numbers **and what they do NOT show**
- [ ] **`docs/TRAPS.md`** — each mistake that is a *shape*, not a one-off
- [ ] **`docs/FEATURE_INVENTORY.md`** — anything added, removed or re-gated,
      incl. its default and whether it is ON
- [ ] **`docs/ICE_Architecture.md`** — the section for any subsystem whose
      behaviour changed
- [ ] **`docs/MODELS.md`** — any model added, retired or re-assigned to a job
- [ ] **`docs/CLEANUP.md`** — every move/rename; one-off scripts kept, never
      deleted
- [ ] **`README.md`** — only if what the project *is* or how it runs changed
- [ ] **`CLAUDE.md`** — ⚑ **USER-GATED.** Propose, show the exact lines, wait.
- [ ] `git status` clean · smoke tests green for the code touched · pushed

## docs/SESSION.md

Gitignored, one session. At the end: mined into the tracked records above first, then MOVED
whole to `logs/session-notes/SESSION-<YYYY-MM-DD>.md` (the session's start date;
add `-b`, `-c` for a second session that day) and `docs/SESSION.md` starts empty —
never deleted (maintainer, 2026-12-06). The dated file is an archive, not working
state — **if it matters tomorrow it belongs in a tracked doc.**

⚠ **A number that lives only in `docs/SESSION.md`, `logs/`, or
`experiments/curation_files/` is LOST** — all three are gitignored, and `/tmp` is
cleared on reboot. Copy any number anyone might cite into a tracked doc, normally
`PROVENANCE.md`, in the same session. See **TRAPS #40**.
