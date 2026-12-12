"""ICE at a 2,000-token memory budget, rebuilt from a saved full-budget read instead of read again (maintainer
2026-12-08; post-FINAL, exploratory): the four points and the six people, the asks FINAL's own 2K reads never covered.

A read saves the input of ICE's budget step (`ranked_candidates`: every piece the legs returned, ranked, before
packing) and the prompt around the memory message. Only three steps depend on the budget, and each is ICE's own
code, called here on the saved pieces:
  1. packing   — HybridRetrievalOrchestrator._enforce_token_budget at 2,000 tokens, in the read's mode (relevance
                 order when the reranker ran: the full read's packed pieces are in ascending candidate rank);
  2. D8        — prompt_budget._fact_sources_in_prompt: a fact drops when every turn it rests on is already shown
                 whole (a retrieved original or a recent-window turn). The saved piece lacks those turn ids, so they
                 are read from the history's store (codex_fact_sources, only the batches the read saw); a piece is a
                 whole turn by ICE's complete_source rule — its text is the stamp plus the stored turn's raw_text;
  3. the memory message — assemble_prompt's header line and pieces joined by a blank line, in packing order
                 (retrieval_evidence_order defaults to "relevance": 843/843 FINAL reads checked keep packing order).
Everything else in the prompt (system, slots, recent turns, question) is the full read's: 1,390/1,390 FINAL pairs
had it identical. Classification, gate and candidates do not depend on the budget; the candidates differed between
FINAL's full and 2K reads on a handful of asks, which is read-to-read variation a rebuild cannot have.

Proven against FINAL's real 2K reads (`--prove`, 13 histories, 1,390 asks; 2026-12-08): every field of the rebuilt
unit equals the real one (read time aside) on 1,379; the other 11 are asks where FINAL's own 2K read got a different
candidate list from its full read (read-to-read variation), and even there the prompt matched on 9. Zero failures.
Each unit written also passes its own check first: the same rebuild at the read's OWN budget must give the read's
saved packing, shown pieces and prompt byte for byte; an ask that fails is not written and is counted in the report.
A shown piece's `source_turns` (grading metadata, not prompt) is copied from the full read where it showed the same
piece; otherwise computed from the store with the read-time rules (turns up to the checkpoint; none from a turn the
read found in cold storage) — the report counts those pieces.

Reads the store read-only (ice_final_main_<history>). No model, no GPU. Condition `full_b2000` (read_passes' name),
in NEW folders only (`local-read-2kr-…`); FINAL's `local-read-2k-<h>` are never written.

    ice_2k.py --source local-read-4p-A --history A       # -> logs/final-run-main/local-read-2kr-4p-A
    ice_2k.py --source local-read-STORY --history STORY  # -> logs/final-run-main/local-read-2kr-STORY
    ice_2k.py --prove A                                  # compare with FINAL's real 2K reads; writes a report only
"""
import argparse
import collections
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
BUDGET = 2_000
CONDITION = "full_b2000"
STAMPS = re.compile(r"^(?:\[[^\]\n]*\]\s*)+")
MEMORY = "=== RETRIEVED CONTEXT ==="
ACK = "Understood — I have the background context. What would you like to know?"


def store(history):
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from src.api.config import settings
    return create_engine(make_url(settings.database_url).set(database=f"ice_final_main_{history.lower()}")).connect()


def fragments(stage, db):
    """The saved candidates as ICE's ContextFragments, with what the save left out read back from the store."""
    from sqlalchemy import text
    from src.retrieval.orchestrator import ContextFragment
    cands = stage["ranked_candidates"]
    rows = sorted({c["source_row"] for c in cands if c["type"] == "episodic" and c.get("source_row")})
    raw = dict(db.execute(text("SELECT id::text, raw_text FROM episodic_memory WHERE id::text = ANY(:i)"),
                          {"i": rows}).all()) if rows else {}
    facts = sorted({f for c in cands if c.get("leg") == "facts" for f in c.get("origin_facts") or ()})
    sources = collections.defaultdict(list)
    if facts:
        for fact, row, batch in db.execute(text("""
                SELECT s.fact_id::text, s.episodic_id::text, s.source_batch::text FROM codex_fact_sources s
                JOIN episodic_memory e ON e.id = s.episodic_id AND e.batch_id = s.source_batch
                WHERE s.fact_id::text = ANY(:f)"""), {"f": facts}):
            sources[fact].append((row, batch))

    def whole(c):           # orchestrator complete_source (episodic and cold legs), kept by the reranker
        turn = raw.get(c.get("source_row")) if c["type"] == "episodic" else None
        kinds = {a[0] for a in c.get("stored_artifact_ids") or ()}
        if not turn or kinds not in ({"episodic_memory"}, {"cold_storage"}) or not c["text"].endswith(turn):
            return False
        prefix = c["text"][:len(c["text"]) - len(turn)]
        return prefix == "" or STAMPS.fullmatch(prefix) is not None

    out = []
    for c in cands:
        seen = set(c.get("origin_batches") or ())
        turns = tuple(sorted({r for f in c.get("origin_facts") or () for r, b in sources[f] if b in seen})) \
            if c.get("leg") == "facts" else ()
        out.append(ContextFragment(
            text=c["text"], source_type=c["type"], score=c["score"], token_count=c["tokens"],
            source_batch_id=c.get("source_row"), origin_batch_ids=tuple(c.get("origin_batches") or ()),
            leg=c.get("leg"), covers_entire_source=whole(c),
            conversation_id="replay" if c.get("source_row") else None, fact_source_row_ids=turns,
            origin_fact_ids=tuple(c.get("origin_facts") or ()),
            stored_artifact_ids=tuple(tuple(x) for x in c.get("stored_artifact_ids") or ())))
    return out


def rebuild(stage, frags, budget):
    """(packed, shown, prompt messages) for `stage` at `budget`, by ICE's own steps."""
    from src.api.prompt_budget import _fact_sources_in_prompt, recent_row_ids
    from src.retrieval.orchestrator import HybridRetrievalOrchestrator
    orch = object.__new__(HybridRetrievalOrchestrator)            # packing needs no session
    orch.max_retrieval_tokens = budget
    key = lambda c: (c.get("leg"), c.get("source_row"), c["text"])
    rank = {key(c): i for i, c in enumerate(stage["ranked_candidates"])}
    order = [rank.get(key(c), -1) for c in stage["budgeted"]]
    packed = orch._enforce_token_budget(list(frags), max_tokens=budget, relevance_order=order == sorted(order))
    if not stage["gate"].get("final_retrieve"):
        return packed, [], stage["prompt_messages"]
    recent = recent_row_ids(stage.get("prompt_artifact_blocks"))
    skip = {f for p in packed if _fact_sources_in_prompt(p, packed, recent) for f in p.origin_fact_ids}
    shown = [p for p in packed if not set(p.origin_fact_ids) & skip]
    base = [m for m in stage["prompt_messages"] if not m["content"].startswith(MEMORY) and m["content"] != ACK]
    head = next((m["content"].split("\n", 1)[0] for m in stage["prompt_messages"] if m["content"].startswith(MEMORY)),
                MEMORY)
    memory = ([{"role": "user", "content": head + "\n" + "\n\n".join(p.text for p in shown)},
               {"role": "assistant", "content": ACK}] if shown else [])
    return packed, shown, base[:-1] + memory + base[-1:]


def shown_as_saved(shown, db, checkpoint, cold_rows=frozenset()):
    """The shown pieces as a read saves them: seed_v3's serialiser, then read_passes.annotate_turns' source turns —
    computed here against today's store, which holds the WHOLE history: a fact's turns stop at the read's checkpoint
    (a fact gains sources later), and a turn the read itself found in cold storage (`cold_rows`: rows of its
    cold-storage candidates) gives no turn, as the read's lookup in episodic_memory found none."""
    from sqlalchemy import text
    from scripts.z1.seed_v3 import fragment
    pieces = [fragment(p, include_text=True) for p in shown]
    # a cold-storage piece's row had left episodic_memory when it was read (the read's lookup found no turn for it);
    # today's store holds the whole history again, so such rows are not looked up
    cold = lambda f: any(a and a[0] == "cold_storage" for a in f.get("stored_artifact_ids") or ())
    rows = sorted({f["source_row"] for f in pieces if f.get("source_row") and not cold(f)})
    facts = sorted({i for f in pieces for i in f.get("origin_facts") or []})
    turn = lambda key: int(str(key).rsplit("-", 1)[-1])
    turn_of = {str(i): turn(k) for i, k in db.execute(text(
        "SELECT id, idempotency_key FROM episodic_memory WHERE id = ANY(CAST(:ids AS uuid[]))"), {"ids": rows})} if rows else {}
    fact_turns = collections.defaultdict(set)
    if facts:
        for fid, key, row in db.execute(text(
                "SELECT s.fact_id, e.idempotency_key, e.id::text FROM codex_fact_sources s JOIN episodic_memory e "
                "ON e.id = s.episodic_id WHERE s.fact_id = ANY(CAST(:ids AS uuid[]))"), {"ids": facts}):
            if turn(key) <= checkpoint and row not in cold_rows:
                fact_turns[str(fid)].add(turn(key))
    for f in pieces:
        turns = {turn_of[f["source_row"]]} if f.get("source_row") in turn_of and not cold(f) else set()
        for i in f.get("origin_facts") or []:
            turns |= fact_turns[i]
        f["source_turns"] = sorted(turns)
    return pieces


def piece_key(f):
    return (f.get("leg"), f.get("source_row"), f.get("text"), tuple(f.get("origin_facts") or ()))


def without_turns(pieces):
    return [{k: v for k, v in f.items() if k != "source_turns"} for f in pieces]


def carry_turns(pieces, saved):
    """Each piece's source_turns as the FULL read saved them at read time (the same piece, the same store state).
    Only a piece the full read did not show keeps the value computed from today's store; returns how many did. Why:
    the read's decay overlay can hold a turn in cold storage at question time, where the read's lookup finds no turn;
    today's store cannot say which turns those were (seen on 175 of 3,519 asks: cold pieces and facts resting on them)."""
    known = {piece_key(f): f.get("source_turns") for f in saved}
    computed = 0
    for f in pieces:
        if piece_key(f) in known:
            f["source_turns"] = known[piece_key(f)]
        else:
            computed += 1
    return computed


def cold_rows_of(stage):
    """Turns the read found in cold storage at question time: the rows of its cold-storage candidates."""
    return frozenset(c["source_row"] for c in stage["ranked_candidates"]
                     if c.get("source_row") and any(a and a[0] == "cold_storage" for a in c.get("stored_artifact_ids") or ()))


def unit_at_2k(unit, db):
    """The 2K unit for a saved full read, or (None, reason) when the read's own rebuild does not reproduce it."""
    from scripts.z1.seed_v3 import fragment
    from src.api.config import settings
    from src.api.context_ledger import ContextLedger
    from src.memory.tokens import count_messages
    stage = unit["stage"]
    if stage["evicted"]:
        return None, "the full read evicted a prompt block"
    frags = fragments(stage, db)
    if stage["budgeted"]:
        packed, shown, messages = rebuild(stage, frags, stage["retrieval_budget"])
        if [fragment(p, include_text=True) for p in packed] != stage["budgeted"]:
            return None, "own-budget packing differs from the saved packing"
        if without_turns(shown_as_saved(shown, db, unit["checkpoint"], cold_rows_of(stage))) != without_turns(stage["selected"]):
            return None, "own-budget shown pieces differ from the saved ones"
        if messages != stage["prompt_messages"]:
            return None, "own-budget prompt differs from the saved prompt"
        packed, shown, messages = rebuild(stage, frags, BUDGET)
    else:
        packed, shown, messages = [], [], stage["prompt_messages"]
    new = copy.deepcopy(stage)
    new["budgeted"] = [fragment(p, include_text=True) for p in packed]
    new["selected"] = shown_as_saved(shown, db, unit["checkpoint"], cold_rows_of(stage))
    computed = carry_turns(new["selected"], stage["selected"])
    new["prompt_messages"] = messages
    new["prompt_tokens"] = count_messages(messages)
    new["selected_tokens"] = sum(f["tokens"] for f in new["selected"])
    for k in ("retrieval_budget", "retrieval_budget_if_retrieved"):
        if new.get(k) is not None:
            new[k] = BUDGET
    new["read_overrides"] = dict(stage["read_overrides"], fixed_budget=BUDGET)
    new["gate"] = dict(stage["gate"], read_seconds=None)          # nothing was read
    old = stage["context_ledger"]
    ledger = ContextLedger(serving_window=old["serving_window"], generation_reserve=old["generation_reserve"],
                           safety_margin=settings.token_count_safety_margin)
    for name, tokens in old["blocks"].items():
        ledger.add(name, count_messages([m for m in messages if m["content"].startswith(MEMORY) or m["content"] == ACK])
                   if name == "evidence" else tokens)
    ledger.evictions = list(old["evictions"])
    new["context_ledger"] = ledger.snapshot()
    out = dict(unit, condition=CONDITION, stage=new,
               rebuilt=dict(source_condition=unit["condition"], budget=BUDGET, method="ice_2k.py",
                            source_turns_from_store=computed,
                            note="re-packed from the saved full read by ICE's own budget code; not read again"))
    return out, None


def build(source, history, out_name=None):
    from experiments.z2 import read_passes as R
    src = RUN / source
    out = RUN / (out_name or source.replace("local-read-", "local-read-2kr-", 1))
    if not out.name.startswith("local-read-2kr-"):
        raise SystemExit(f"refusing to write outside a local-read-2kr- folder: {out.name}")
    db = store(history)
    tally, failed, memory, prompt = collections.Counter(), [], 0, 0
    for p in sorted((src / "units" / "full_default").glob("*.json")):
        unit = json.loads(p.read_text())
        tally["asks"] += 1
        new, why = unit_at_2k(unit, db)
        if new is None:
            tally["not rebuildable: " + why] += 1
            failed.append(dict(ask=unit["ask"]["id"], checkpoint=unit["checkpoint"], reason=why))
            continue
        R.write_unit(out / "units" / CONDITION / p.name, new)
        tally["written"] += 1
        tally["pieces whose source_turns were computed from the store"] += new["rebuilt"]["source_turns_from_store"]
        tally["shown memory"] += bool(new["stage"]["selected"])
        memory, prompt = memory + new["stage"]["selected_tokens"], prompt + new["stage"]["prompt_tokens"]
    db.close()
    n = max(1, tally["written"])
    report = dict(history=history, source=source, condition=CONDITION, budget=BUDGET, **tally,
                  mean_memory_tokens=round(memory / n), mean_prompt_tokens=round(prompt / n), not_rebuilt=failed)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return {k: v for k, v in report.items() if k != "not_rebuilt"}


def prove(history):
    """Rebuild FINAL's 2K asks from FINAL's full reads and compare every field with FINAL's real 2K units."""
    db = store(history)
    full = {}
    for p in (RUN / f"local-read-{history}" / "units" / "full_default").glob("*.json"):
        u = json.loads(p.read_text())
        full[(u["ask"]["id"], u["checkpoint"])] = u
    tally, differ = collections.Counter(), []
    for p in sorted((RUN / f"local-read-2k-{history}" / "units" / CONDITION).glob("*.json")):
        real = json.loads(p.read_text())
        u = full.get((real["ask"]["id"], real["checkpoint"]))
        tally["asks"] += 1
        if u is None:
            tally["no full read"] += 1
            continue
        same_input = [c["text"] for c in u["stage"]["ranked_candidates"]] == \
                     [c["text"] for c in real["stage"]["ranked_candidates"]]
        tally["candidates differed at 2K (read-to-read)"] += not same_input
        new, why = unit_at_2k(u, db)
        if new is None:
            tally["not rebuildable: " + why] += 1
            continue
        a, b = new["stage"], real["stage"]
        fields = sorted(k for k in set(a) | set(b) if k != "gate" and a.get(k) != b.get(k))
        fields += [f"gate.{k}" for k in sorted(set(a["gate"]) | set(b["gate"]))
                   if k != "read_seconds" and a["gate"].get(k) != b["gate"].get(k)]
        tally["prompt byte-exact"] += a["prompt_messages"] == b["prompt_messages"]
        tally["every field equal (but read time)"] += not fields
        if fields:
            differ.append(dict(ask=real["ask"]["id"], same_candidates=same_input, fields=fields))
    db.close()
    out = RUN / "local-read-2kr-proof"
    out.mkdir(parents=True, exist_ok=True)
    bad = sum(d["same_candidates"] for d in differ) + sum(v for k, v in tally.items() if k.startswith("not rebuildable"))
    report = dict(history=history, **tally, failed=bad, differ=differ)
    # the report under its plain name only when the proof holds, so a failed proof never counts as a finished stage
    (out / (f"{history}.json" if not bad else f"{history}.FAILED.json")).write_text(json.dumps(report, indent=1) + "\n")
    return {k: v for k, v in report.items() if k != "differ"}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--source", help="a saved full-read folder, e.g. local-read-4p-A or local-read-STORY")
    parser.add_argument("--history", help="the history whose store the read used")
    parser.add_argument("--prove", metavar="HISTORY", help="compare with FINAL's real 2K reads of HISTORY")
    a = parser.parse_args()
    if a.prove:
        report = prove(a.prove)
        print(json.dumps(report))
        if report["failed"]:
            print(f"PROOF FAILED on {report['failed']} asks whose 2K read saw the same candidates — see local-read-2kr-proof/"
                  f"{a.prove}.FAILED.json", file=sys.stderr)
            return 1
    elif a.source and a.history:
        print(json.dumps(build(a.source, a.history)))
    else:
        parser.error("--source and --history, or --prove")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
