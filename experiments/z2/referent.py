"""Referent check: does a question asked again now mean a NEWER thing of the same kind? (pre-registration revision 39)

The forward walk (walk_audit.py) asks whether anything between a key's evidence and the ask CHANGES the answer, and its
temporal-anchor rule says a different, later event of the same kind is not a change. That is right for a change, and
it leaves one case open: a question asked again later, in its first words, whose words now fit a newer event or item
better than the one its key names (a second trip, a second time someone left school). Its key still names
the first one, so an answer about the newer one is graded wrong and an answer stuck on the old one is graded right.

This check reads the question at the point it is asked again: the original messages between its first ask and this
ask most similar to the QUESTION alone (not its answer, which would pull the same event back), and a verifier from a
family that writes no ground truth (FINAL: MiMo, as the walk) says whether a person asking it now would mean a newer
thing of the same kind. Its quote is checked against the originals.

    no         the key stands
    yes        the key becomes the newer thing: the ledger entry citing that message when there is one, else the
               verifier's answer with its checked quote as the citation; the old key's values are kept as `earlier`,
               which the grader never sees as superseded, so naming both is not an error and naming only the old one
               does not satisfy the key
    ambiguous  the words fit both and nothing decides: the ask is held at that point (logged, not graded)
A `yes` whose quote is not found in that message is held too. Every decision is in referent.json, with the reply.
"""

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import ledger as L
from experiments.z2 import ledger_merge as M
from experiments.z2 import questions as Q
from experiments.z2.walk_audit import candidates

POLICY = "ice-referent-check-1"
TOP_K = 12
REFERENT_SYSTEM = """A QUESTION about a long conversation between a user and an AI assistant was first asked at turn
FIRST_ASKED, when its answer was ANSWER. It is now asked again, in the same words, at turn ASKED_NOW. LATER_TURNS are
messages from the same conversation between those two turns (turn numbers given), the ones closest to the question.
Asked at turn ASKED_NOW, would a person most naturally mean a NEWER instance of the same kind of thing — another event,
occasion, item or episode that the question's words fit at least as well as the one ANSWER describes, which happened
or was told later — rather than the one ANSWER describes?
NOT a newer referent: the same thing updated, corrected or continued (that is a change, checked elsewhere); ANSWER
restated or repeated; a later thing the question's words do not fit as well as ANSWER's (the question names a detail
only ANSWER's thing has); a later topic that merely mentions the same people or words.
Say "ambiguous" only when the words fit both equally and nothing in the question decides between them.
If yes, copy an exact quote (3-40 words, character for character) from the message that tells the newer thing, and
give the answer the question has about that newer thing.
Return only JSON: {"moved": "yes"|"no"|"ambiguous", "turn": <int or null>, "role": "user|assistant|null",
"quote": "<exact quote or null>", "new_answer": "<the answer about the newer thing, or null>",
"reason": "<one sentence>"}"""


def occurrence_id(o):
    return f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}"


def audit(history, occurrences, first_turn, originals, index, path, *, models, verifier):
    """{occurrence id: decision} for every occurrence asked after its family's first ask; written to *path*.
    *first_turn*: {family: the checkpoint of its first ask}. Resumable: replies are cached beside *path*."""
    path = Path(path)
    calls = M.Calls(path.with_name(path.stem + "-raw.jsonl"))
    session = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{POLICY}|{history}"))
    asked = [o for o in occurrences if not o.get("expected_abstention") and o["family"] in first_turn
             and o["checkpoint_turn"] > first_turn[o["family"]]]
    decisions = {}
    for o, qv in zip(asked, Q.embed([o["question"] for o in asked]) if asked else []):
        start, end = first_turn[o["family"]], o["checkpoint_turn"]
        shown = candidates(index, qv, start, end, top_k=TOP_K)
        base = dict(family=o["family"], checkpoint=end, first=start, type=o.get("type"), shown=len(shown))
        if not shown:
            decisions[occurrence_id(o)] = dict(base, moved="no", note="no turns between the asks")
            continue
        prompt = json.dumps(dict(QUESTION=o["question"], ANSWER=o["reference"].get("required", []), FIRST_ASKED=start,
                                 ASKED_NOW=end, LATER_TURNS=[dict(turn=t, role=r, text=text) for t, r, text in shown]),
                            ensure_ascii=False)
        try:
            reply = Q.ask_object(calls, verifier, models[verifier][1], models[verifier][0], REFERENT_SYSTEM, prompt,
                                 session, max_output_tokens=8000) or {}
        except Exception as exc:                   # this occurrence only; a rerun resumes from the cache
            decisions[occurrence_id(o)] = dict(base, moved=None, error=f"{type(exc).__name__}: {exc}"[:300])
            continue
        moved = reply.get("moved") if reply.get("moved") in ("yes", "no", "ambiguous") else None
        row = dict(base, moved=moved, reply=reply)
        if moved == "yes":
            turn, role = reply.get("turn"), reply.get("role")
            ok = isinstance(turn, int) and start < turn <= end and role in ("user", "assistant")
            row["citation"] = L.resolve(originals, turn, role, reply.get("quote") or "") if ok else None
        decisions[occurrence_id(o)] = row
    summary = summarize(history, decisions)
    path.write_text(json.dumps(dict(summary, decisions=decisions), ensure_ascii=False, indent=1, default=str) + "\n")
    return summary


def summarize(history, decisions):
    rows = list(decisions.values())
    return dict(policy=POLICY, history=history, checked=len(rows),
                no=sum(r["moved"] == "no" for r in rows), yes=sum(r["moved"] == "yes" for r in rows),
                yes_quote_unverified=sum(r["moved"] == "yes" and not r.get("citation") for r in rows),
                ambiguous=sum(r["moved"] == "ambiguous" for r in rows), errors=sum(r["moved"] is None for r in rows))


def apply(occurrence, decision, entries=()):
    """(occurrence, held reason or None). *entries*: ledger entries, to key a moved referent on the entry that cites
    the newer message (nearest its answer when several do)."""
    if decision is None:
        return occurrence, "referent check not run yet"
    moved = decision.get("moved")
    if moved == "no":
        return occurrence, None
    if moved is None:
        return occurrence, "referent check failed (rerun)"
    if moved == "ambiguous":
        return occurrence, "referent ambiguous at this point"
    cite = decision.get("citation")
    if not cite:
        return occurrence, "referent moved, quote not found"
    new_answer = decision["reply"].get("new_answer") or ""
    citing = [e for e in entries if e.get("valid_from_turn", 0) <= occurrence["checkpoint_turn"]
              and (e.get("valid_until_turn") is None or e["valid_until_turn"] > occurrence["checkpoint_turn"])
              and any(c.get("turn") == cite["turn"] and c.get("role") == cite["role"] for c in e.get("citations", []))]
    if len(citing) > 1 and new_answer:
        import numpy as np
        vecs = Q.embed([new_answer] + [e["value"] for e in citing])
        citing = [citing[int(np.argmax(vecs[1:] @ vecs[0]))]]
    old = occurrence["reference"]
    if citing:
        e = citing[0]
        ref = dict(required=[e["value"]], citations=list(e["citations"]), entry=e["id"], source="ledger")
    elif new_answer:
        ref = dict(required=[new_answer], citations=[cite], source="checker")
    else:
        return occurrence, "referent moved, no answer given"
    ref["earlier"] = list(old.get("required", []))
    return dict(occurrence, reference=ref, referent_moved=True), None
