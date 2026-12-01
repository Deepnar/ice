"""SCA without a re-run: the claim check's "confirmed invented" verdicts re-checked against the text.

The claim check (grade.check_claims) shows its judge at most CLAIM_PASSAGES passages per answer, shared
by all of that answer's claims; long chats repeat near-identical passages, so the passage that states a
claim is often never shown, and "not found" is recorded as confirmed invented (found 2026-11-30: of the
invented verdicts carrying names or numbers, 46% have every such detail in the conversation before the
question). This re-checks those verdicts mechanically, no model call:

  a "confirmed invented" claim is withdrawn when every distinctive detail it carries — a `quoted`
  value, a multi-word proper name, a number — occurs in the conversation's own text at or before the
  question's checkpoint. A claim with no such detail keeps its verdict (it cannot be checked this way).

Three SCA variants per suite and condition, all on the same graded answers:
  sca_judged    the pipeline's SCA (correct, not outdated, nothing invented)
  sca_rechecked the same, with the withdrawn verdicts no longer counted as invented
  sca_core      correct and not outdated (the invented-claim part left out entirely)
  sca_claim_recheck  the pipeline's SCA with the judge's own re-check of the flagged claims in place
                (claim_recheck.py, pre-registration revision 22) — "—" until that grade folder's re-check exists

    uv run --no-sync python experiments/final/sca_recheck.py
writes logs/final-run-main/final-sca-recheck.{json,md}
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.claim_recheck import overlay  # noqa: E402
from experiments.z2 import scoring as S  # noqa: E402

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
SYSTEMS = ("mem0", "amem", "graphiti")
MAIN = ("full_default", "bare_vector", "long_context", "recent_only")
SUITES = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
          "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}
CHECKPOINT = re.compile(r"@(\d+)#")


def norm(text):
    return re.sub(r"\s+", " ", text or "").lower()


def details(claim):
    """The checkable details of a claim: quoted values, multi-word proper names, numbers."""
    found = {m.lower() for m in re.findall(r"`([^`]{3,})`", claim)}
    found |= {m.lower() for m in re.findall(r"\b[A-Z][a-z]+(?:\s+(?:and\s+|of\s+)?[A-Z][a-z]+)+\b", claim)}
    found |= set(re.findall(r"\b\d[\d,.:/-]*\d\b|\b\d{2,}\b", claim))
    return {d for d in found if len(d) >= 2 and not d.startswith(("turn ", "you "))}


class Conversation:
    def __init__(self, history):
        from experiments.z2.ledger import load_history
        self.turns = [norm(f"{r['prompt']} \n {r['response']}") for r in load_history(history)]
        self.cache = {}

    def upto(self, checkpoint):
        if checkpoint not in self.cache:
            self.cache[checkpoint] = " ".join(self.turns[:checkpoint])
        return self.cache[checkpoint]


def rechecked(verdict, ask, conv, tally):
    """grade.py's verdict with the invented claims that the conversation disproves withdrawn."""
    m = CHECKPOINT.search(ask)
    text = conv.upto(int(m.group(1)) if m else len(conv.turns))
    left = 0
    for claim, v in (verdict.get("claims") or {}).items():
        if v != "confirmed_invented":
            continue
        tally["invented"] += 1
        d = details(claim)
        if d and all(x in text for x in d):
            tally["withdrawn"] += 1
        else:
            left += 1
    return dict(verdict, invented=left)


def outcomes_for(histories):
    """{(condition, "h|ask"): {sca_judged, sca_rechecked, sca_core, m1}} and the tallies."""
    out, tally, asks = {}, {}, set()
    for h in histories:
        conv = Conversation(h)
        question_set = json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"]
        sources = [(FINAL / f"grade-{h}" / "grades.json", MAIN)] + [
            (Z4 / f"grade-z4-{s}-{h}" / "grades.json", (s,)) for s in SYSTEMS]
        for path, conds in sources:
            graded = json.loads(path.read_text())["graded"]
            done = path.parent / "claims-recheck.json"
            again = overlay(graded, done) if done.exists() and json.loads(done.read_text()).get("finished") else None
            for key, g in graded.items():
                cond, ask = key.split("|", 1)
                if cond not in conds or ask not in question_set:
                    continue
                t = tally.setdefault(cond, dict(invented=0, withdrawn=0))
                o, r = S.outcome(g), S.outcome(rechecked(g, ask, conv, t))
                if o is None:
                    continue
                k = f"{h}|{ask}"
                asks.add(k)
                out[(cond, k)] = dict(m1=o["m1"], sca_judged=o["m2"], sca_rechecked=r["m2"],
                                      sca_core=o["m1"] and not o["outdated"],
                                      sca_claim_recheck=S.outcome(again[key])["m2"] if again else None)
    return out, tally, sorted(asks)


def suite(histories):
    out, tally, asks = outcomes_for(histories)
    conds = [c for c in MAIN + SYSTEMS if any((c, a) in out for a in asks)]
    rates = {}
    for c in conds:
        rows = [out[(c, a)] for a in asks if (c, a) in out]
        rates[c] = dict(graded=len(rows), **{m: round(sum(r[m] for r in rows) / len(rows), 4)
                                             for m in ("m1", "sca_judged", "sca_rechecked", "sca_core")},
                        sca_claim_recheck=(round(sum(r["sca_claim_recheck"] for r in rows) / len(rows), 4)
                                           if all(r["sca_claim_recheck"] is not None for r in rows) else None),
                        invented_verdicts=tally.get(c, {}).get("invented"),
                        withdrawn=tally.get(c, {}).get("withdrawn"))
    tests = {}
    for base in [c for c in conds if c != "full_default"]:
        for m in ("sca_judged", "sca_rechecked", "sca_core", "sca_claim_recheck"):
            if m == "sca_claim_recheck" and any(rates[c][m] is None for c in ("full_default", base)):
                continue
            tests[f"ICE vs {base} · {m}"] = S.compare(S.paired(out, "full_default", base, m, asks))
    return dict(histories=list(histories), questions=len(asks), rates=rates, ice_vs=tests)


def pct(x):
    return "—" if x is None else f"{x * 100:.1f}"


def markdown(res):
    lines = ["# SCA re-checked against the conversation text (no re-run)", "",
             "sca_judged = the pipeline's · sca_rechecked = invented verdicts the text disproves withdrawn · "
             "sca_core = correct and not outdated", ""]
    for name, r in res.items():
        lines += [f"## {name} — {r['questions']} questions", "",
                  "| condition | graded | ACC | SCA judged | SCA rechecked | SCA claim re-checked | SCA core | invented verdicts | withdrawn |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for c, v in r["rates"].items():
            lines.append(f"| {c} | {v['graded']} | {pct(v['m1'])} | {pct(v['sca_judged'])} | {pct(v['sca_rechecked'])} | "
                         f"{pct(v['sca_claim_recheck'])} | {pct(v['sca_core'])} | {v['invented_verdicts']} | {v['withdrawn']} |")
        lines += ["", "| ICE vs | measure | pairs | difference | 95% interval | McNemar p |", "|---|---|---|---|---|---|"]
        for k, t in r["ice_vs"].items():
            if t.get("pairs"):
                base, m = k.removeprefix("ICE vs ").split(" · ")
                ci = t.get("ci95")
                lines.append(f"| {base} | {m} | {t['pairs']} | {t['diff'] * 100:+.1f} | "
                             f"{'—' if not ci else f'{ci[0] * 100:+.1f} … {ci[1] * 100:+.1f}'} | {t['p']:.3g} |")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    res = {name: suite(hs) for name, hs in SUITES.items()}
    (FINAL / "final-sca-recheck.json").write_text(json.dumps(res, indent=1) + "\n")
    (FINAL / "final-sca-recheck.md").write_text(markdown(res))
    print(FINAL / "final-sca-recheck.md")


if __name__ == "__main__":
    main()
