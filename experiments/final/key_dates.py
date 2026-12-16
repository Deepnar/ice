"""Synthetic questions about a past month whose answer key moved on to a later value (found 2026-12-16, in the answers).

S9 asks "what was the storage quota in April?" both before and after the quota changes in June. The key of such an ask is
computed as every other key is, from the facts valid when it is ASKED, so after June it requires June's value and calls
April's superseded: an answer giving April's value for April, which is right, is graded as outdated. No model is needed to
find these: the plan dates every session and every change.

wrong_month_keys()   {history|ask: (the value valid at the end of the month asked about, the value the key requires)}
main                 writes experiments/final/results/KEY_DATES.{json,md}: the asks, and every comparison with and without them

The grades are kept as run (the judge is no longer available); the scores' main tables keep these asks, for every system alike,
and the paper prints what leaving them out changes. union.py's counts of old values given after a change leave them out.
"""
import datetime
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

PLANS, OUT = ROOT / "experiments/synth/plans", ROOT / "experiments/final/results"
HISTORIES = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")
MONTHS = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
IN_MONTH = re.compile(r"\b(?:in|back in) (" + "|".join(MONTHS) + r")\b", re.I)


def _rows(path):
    data = json.loads(path.read_text())
    return data if isinstance(data, list) else next(v for v in data.values() if isinstance(v, list))


def wrong_month_keys():
    out = {}
    for h in HISTORIES:
        day, turn = {}, 0
        for session in json.loads((PLANS / f"{h}.json").read_text())["sessions"]:
            for _ in range(session["pairs"]):
                turn += 1
                day[turn] = datetime.date.fromisoformat(session["date"])
        values = defaultdict(list)
        for e in _rows(PLANS / f"{h}.ledger.json"):
            values[e["id"].rsplit(".", 1)[0]].append((e["valid_from_turn"], e["value"].split(": ", 1)[-1]))
        probes = {o["family"]: (o.get("ask") or {}).get("probe") or "" for o in _rows(PLANS / f"{h}.final-occurrences.json")}
        for path in (PLANS / f"{h}.final-occurrences.json", ROOT / f"logs/final-fourpoint/{h}/occurrences.json"):
            for o in _rows(path):
                month = IN_MONTH.search(probes.get(o["family"], ""))
                required = (o.get("reference") or {}).get("required")
                if not month or not required or len(values[o["family"]]) < 2:
                    continue
                asked, m = day[o["checkpoint_turn"]], MONTHS[month.group(1).lower()]
                if asked < datetime.date(asked.year, m, 1):           # the month had not come yet: no past value to mistake
                    continue
                end = datetime.date(asked.year + (m == 12), m % 12 + 1, 1) - datetime.timedelta(1)
                valid = [v for t, v in sorted(values[o["family"]]) if day[t] <= end]
                if valid and valid[-1] != required[0]:
                    out[f"{h}|{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}"] = (valid[-1], required[0])
    return out


def main():
    from experiments.final import union as U
    wrong = wrong_month_keys()
    obs, facts, _ = U.observations(U.SYNTHETIC)
    for h in U.SYNTHETIC:                                             # the registered run: the baselines without dates
        for ask, q in U.per_question(U.FINAL / f"grade-{h}").items():
            for c, name in (("bare_vector", "vector, no dates"), ("long_context", "long context, no dates")):
                o = q["outcomes"].get(c)
                if o and o.get("m1") is not None:
                    obs[(name, f"{h}|{ask}")] = o
    result = {"asks": {k: dict(valid_in_the_month=a, key_requires=b) for k, (a, b) in sorted(wrong.items())}}
    everything = [k for k in facts]
    registered = [k for k in everything if ("long context, no dates", k) in obs or ("vector, no dates", k) in obs]
    changed = [k for k in everything if facts[k].get("updated")]
    md = ["# Synthetic questions about a past month whose key had moved on", "", "Written by `experiments/final/key_dates.py`; do not edit by hand.", "",
          f"{sum(k in facts for k in wrong)} asks of {len(everything)} on the synthetic suite, {len({U.family(k) for k in wrong if k in facts})} questions, all in "
          f"{', '.join(sorted({k.split('|')[0] for k in wrong}))}. Main scores keep them.", ""]
    for name, keys, bases in (("every ask", everything, ("vector", "long context", "Mem0", "A-Mem", "Graphiti")), ("changed facts", changed, ("vector", "long context")),
                              ("the registered run", registered, ("vector, no dates", "long context, no dates"))):
        kept = [k for k in keys if k not in wrong]
        row = dict(asks=len(keys), affected=len(keys) - len(kept))
        md += [f"| {name}: {row['asks']} asks, {row['affected']} affected | as run | without them | ICE minus it, as run | without them |", "|---|---|---|---|---|"]
        for s in ("ICE", *bases):
            acc = [round(sum(v) / len(v), 4) for ks in (keys, kept) for v in [[obs[(s, k)]["m1"] for k in ks if (s, k) in obs]]]
            row[s] = dict(as_run=acc[0], without=acc[1])
            gaps = ["", ""]
            if s != "ICE":
                row[s]["gap_as_run"], row[s]["gap_without"] = (U.versus(obs, ks, s) for ks in (keys, kept))
                gaps = [f"{100 * g['diff']:+.1f} [{100 * g['ci95'][0]:+.1f}, {100 * g['ci95'][1]:+.1f}] p {g['p']:.4f}" for g in (row[s]["gap_as_run"], row[s]["gap_without"])]
            md.append(f"| {s} | {100 * acc[0]:.1f} | {100 * acc[1]:.1f} | {gaps[0]} | {gaps[1]} |")
        md.append("")
        result[name] = row
    md += ["| ask | valid in the month asked about | the key requires |", "|---|---|---|"] + [f"| {k} | {a} | {b} |" for k, (a, b) in sorted(wrong.items())]
    (OUT / "KEY_DATES.json").write_text(json.dumps(result, indent=1) + "\n")
    (OUT / "KEY_DATES.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:32]))


if __name__ == "__main__":
    main()
