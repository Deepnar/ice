"""What ICE's prompts are made of, and which part brought the evidence: no model call, from the saved prompts (2026-12-16).

For every answer of ICE's shipped configuration, the read stage saved the tokens of each block of the prompt and, for each retrieved piece, the leg
that found it, its tokens and the turns it comes from. A piece found by two legs at once is its own row (bm25+vector).
  blocks     system prompt, standing slots, recent turns, retrieved memory, the question: mean tokens and share of the whole prompt
  legs       the retrieved memory by leg: pieces, tokens, share of the memory's tokens
  evidence   the turns an answer key cites, by leg: the share each leg's pieces reach, and the share only that leg reaches
A question where ICE fetched no memory counts with no memory. The benchmarks' answer keys cite turns only on LoCoMo; LongMemEval and BEAM show the
make-up alone.

    uv run --no-sync python experiments/final/payload.py      writes experiments/final/results/PAYLOAD.{json,md}
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402

BLOCKS = ("system_prompt", "slots", "recent_turns", "evidence", "user_message")
LEGS = ("facts", "vector", "bm25", "bm25+vector", "cold")
COND = "full_default"


def read(path):
    """(blocks, [(leg, tokens, turns)]) of one saved prompt."""
    s = json.loads(path.read_text())["stage"]
    blocks = (s.get("context_ledger") or {}).get("blocks") or {}      # a rebuilt 2,000-token prompt saved no ledger: the memory alone
    return blocks, [(p.get("leg") or p.get("type") or "?", p.get("tokens") or 0, R.source_turns(p)) for p in s.get("selected") or []]


def rows(places, asks):
    """One row per asked question that has a saved prompt, with the turns its key cites."""
    import hashlib
    out = []
    for ask, ev in asks.items():
        for folder, cond in places:
            p = next((q for n in (hashlib.sha256(ask.encode()).hexdigest()[:24], ask) if (q := folder / "units" / cond / f"{n}.json").exists()), None)
            if p:
                out.append((*read(p), ev))
                break
    return out


def table(data):
    n = len(data)
    blocks = {b: sum(x[0].get(b) or 0 for x in data) / n for b in BLOCKS}
    ledgers = any(x[0] for x in data)
    other = sum(v for x in data for k, v in x[0].items() if k not in BLOCKS) / n
    whole = (sum(blocks.values()) + other) if ledgers else sum(t for x in data for _, t, _ in x[1]) / n
    seen = sorted({leg for x in data for leg, _, _ in x[1]})
    tokens = {leg: sum(t for x in data for l, t, _ in x[1] if l == leg) / n for leg in seen}
    memory = sum(tokens.values()) or 1
    res = dict(questions=n, with_memory=round(sum(bool(x[1]) for x in data) / n, 4), prompt_tokens=round(whole), other=round(other, 1),
               blocks={b: dict(tokens=round(v, 1), share=round(v / whole, 4)) for b, v in blocks.items()},
               legs={leg: dict(pieces=round(sum(l == leg for x in data for l, _, _ in x[1]) / n, 2), tokens=round(tokens[leg], 1),
                               share_of_memory=round(tokens[leg] / memory, 4), share_of_prompt=round(tokens[leg] / whole, 4)) for leg in seen})
    cited = [x for x in data if x[2]]
    if cited:
        reach, only = defaultdict(float), defaultdict(float)
        for _, pieces, ev in cited:
            by = defaultdict(set)
            for leg, _, turns in pieces:
                by[leg] |= turns & ev
            for leg, got in by.items():
                reach[leg] += len(got) / len(ev)
                only[leg] += len(got - set().union(*(v for l, v in by.items() if l != leg))) / len(ev)
        res["evidence"] = dict(questions=len(cited), all_legs=round(sum(len(set().union(*(t for _, _, t in x[1])) & x[2]) / len(x[2]) if x[1] else 0 for x in cited) / len(cited), 4),
                               legs={leg: dict(reached=round(reach[leg] / len(cited), 4), only_this_leg=round(only[leg] / len(cited), 4)) for leg in seen})
    return res


def said_by(occurrence):
    """Who holds the cited evidence: {"user"}, {"assistant"} or both."""
    return {str(c.get("role")) for c in (occurrence.get("reference") or {}).get("citations") or [] if c.get("turn") is not None}


def lsrep(hs, system="ICE", who=None):
    """*system*: ICE or ICE 2K. *who*: only the questions whose evidence that speaker alone holds."""
    data = []
    for h in hs:
        occ = E.keys(h)
        asks = {a for folder, conds in U.sources(h) if COND in conds for a in U.per_question(folder)}
        if who:
            asks = {a for a in asks if not occ[a].get("expected_abstention") and said_by(occ[a]) == {who}}
        data += rows(E.selections(h)[system], {a: set() if occ[a].get("expected_abstention") else R.cited(occ[a]) for a in asks})
    return data


def benchmark(pattern, keys=None):
    """Every saved prompt of the shipped configuration under the folders *pattern* names; *keys(folder)* gives {ask: cited turns} where there are any."""
    data = []
    for folder in sorted(f for f in U.FINAL.glob(pattern) if f.is_dir()):
        if keys:
            data += rows([(folder, COND)], keys(folder))
        else:
            data += [(*read(p), set()) for p in sorted((folder / "units" / ("full" if folder.name == "local-lmes" else COND)).glob("*.json"))]
    return data


def locomo_keys(folder):
    occ = json.loads((ROOT / "logs/final-locomo" / folder.name.removeprefix("local-read-LOCOMO-") / "occurrences.json").read_text())
    return {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": set() if o.get("expected_abstention") else R.cited(o) for o in occ}


def markdown(res):
    pc = lambda x: f"{100 * x:.1f}"
    out = ["# What ICE's prompts are made of", "", "Written by `experiments/final/payload.py`; do not edit by hand. The shipped configuration, every answered question. Means over questions.", ""]
    for name, t in res.items():
        out += [f"## {name}", "", f"{t['questions']} questions, {t['prompt_tokens']:,} tokens a prompt; memory fetched on {pc(t['with_memory'])}%.", "",
                "| block | tokens | % of the prompt |", "|---|---|---|"] + [f"| {b} | {r['tokens']:,} | {pc(r['share'])} |" for b, r in t["blocks"].items()] + [""]
        ev = (t.get("evidence") or {}).get("legs") or {}
        if ev:
            out += [f"All legs together reach {pc(t['evidence']['all_legs'])}% of the cited turns ({t['evidence']['questions']} questions with evidence).", ""]
        out += ["| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |", "|" + "---|" * 7]
        out += [f"| {l} | {r['pieces']} | {r['tokens']:,} | {pc(r['share_of_memory'])} | {pc(r['share_of_prompt'])} | " + (f"{pc(ev[l]['reached'])} | {pc(ev[l]['only_this_leg'])} |" if l in ev else "— | — |")
                for l, r in t["legs"].items()] + [""]
    return "\n".join(out) + "\n"


def main():
    groups = {"six people": U.REAL, "private": U.PRIVATE, "synthetic": U.SYNTHETIC, "all 19 histories": U.REAL + U.PRIVATE + U.SYNTHETIC}
    res = {n: table(lsrep(hs)) for n, hs in groups.items()}
    real = U.REAL + U.PRIVATE
    res["real people (six + private)"] = table(lsrep(real))
    for who in ("user", "assistant"):
        res[f"real people, evidence only in the {who}'s words"] = table(lsrep(real, who=who))
    res["real people, 2,000 tokens"], res["synthetic, 2,000 tokens"] = table(lsrep(real, "ICE 2K")), table(lsrep(U.SYNTHETIC, "ICE 2K"))
    for name, pattern, keys in (("LoCoMo", "local-read-LOCOMO-conv-*", locomo_keys), ("LongMemEval-S", "local-lmes", None), ("BEAM 100K", "local-read-BEAM-100K-*", None), ("BEAM 500K", "local-read-BEAM-500K-*", None)):
        data = benchmark(pattern, keys)
        print(name, len(data), flush=True)
        if data:
            res[name] = table(data)
    (U.OUT / "PAYLOAD.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "PAYLOAD.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
