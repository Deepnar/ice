"""Breakdowns of full LSREP that a reader of paper 3 would ask for: no model call, all from saved grades and selections (2026-12-16).

Asked for by the cold review of the paper (WRITING_RULES R12). Exploratory: every score was known. On union.py's observations, the dated baselines.
  so_far      ICE, vector and long context by how much conversation had been read when the question was asked. Real and synthetic histories
              differ in length; at the same length the memory budget covers the same share of both
  speaker     by whose words hold the evidence: the turns a key cites are the user's, the assistant's, or both
  quotes      real histories' keys quote the exact words; how often those words reached the prompt (stricter than "a piece of that turn arrived")
  pieces      what one returned piece is, per system: its tokens and how many turns it comes from
  followed    the questions of the 25% point that all three systems were graded on at all four points: the same n everywhere
  moves       right answers lost and wrong ones regained between two points, split by whether the key had changed in between
  old_value   how often the replaced value is given as current, per suite, on every ask after a change and on the first one
  estimators  the registered questions, ICE minus each baseline without and with dates, weighted per ask and per question
  building    how many ledger entries and questions stand behind each real history
  unit        ICE minus vector with the history as the unit (t interval)
  same_verdict  asks where two systems got the same verdict

    uv run --no-sync python experiments/final/breakdowns.py      writes experiments/final/results/BREAKDOWNS.{json,md}
"""
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.key_dates import wrong_month_keys  # noqa: E402

W_LEDGER = ROOT / "logs/z2-ledger-detail-2026-10-18-r2/B/ledger.json"                # WORLD's, kept with the development records
BINS = ((0, 32), (32, 64), (64, 128), (128, 256), (256, 512), (512, 10_000))       # thousand tokens read so far
T975 = {5: 2.571, 4: 2.776, 7: 2.365}
GROUPS = {"six people": U.REAL, "private": U.PRIVATE, "real people": U.REAL + U.PRIVATE, "synthetic": U.SYNTHETIC}
ALL = U.REAL + U.PRIVATE + U.SYNTHETIC


def selection(places, ask):
    import hashlib
    for folder, cond in places:
        for name in (hashlib.sha256(ask.encode()).hexdigest()[:24], ask):
            p = folder / "units" / cond / f"{name}.json"
            if p.exists():
                return (json.loads(p.read_text()).get("stage") or {}).get("selected") or []
    return None


def words(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def collect():
    """Per ask: tokens read so far, who holds the evidence, quotes that arrived, evidence found; and every system's pieces."""
    from experiments.z2.ledger import load_history, pair_tokens
    facts, pieces = {}, {s: defaultdict(list) for s in E.NAMES}
    for h in ALL:
        turns, occ, places = load_history(h), E.keys(h), E.selections(h)
        so_far, total = [], 0
        for t in range(1, len(turns) + 1):
            total += pair_tokens(turns, t)
            so_far.append(total)
        asks = {a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)}
        for ask in sorted(asks):
            o, f = occ[ask], {"so_far": so_far[min(int(U.ID.match(ask).group(2)), len(turns)) - 1]}
            f["key"] = json.dumps([(o.get("reference") or {}).get(x) for x in ("required", "superseded")], sort_keys=True)
            cites, ev = [c for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None], R.cited(o)
            if ev and not o.get("expected_abstention"):
                f["speaker"] = "+".join(sorted({str(c.get("role")) for c in cites}))
                quotes = [words(c["quote"]) for c in cites if c.get("quote")]
                for s in E.NAMES:
                    sel = selection(places[s], ask)
                    if sel is None:
                        continue
                    got = set().union(*[R.source_turns(p) for p in sel]) if sel else set()
                    f[f"found {s}"] = len(got & ev) / len(ev)
                    if quotes and s in ("ICE", "vector"):
                        text = words(" \n ".join(p.get("text") or "" for p in sel))
                        f[f"quote {s}"] = sum(q in text for q in quotes) / len(quotes)
                    if s == "vector":
                        for p in sel:
                            pieces[s]["user " + ("synthetic" if h in U.SYNTHETIC else "real")].append(p.get("role") == "user")
                    for p in sel:
                        pieces[s]["turns"].append(len(R.source_turns(p)))
                        if p.get("tokens") is not None:
                            pieces[s]["tokens"].append(p["tokens"])
            facts[f"{h}|{ask}"] = f
        print(h, len(asks), flush=True)
    return facts, pieces


def led(obs, keys, facts):
    """One row: the three systems, ICE minus each, and the evidence ICE and vector found there."""
    row = U.cut(obs, keys)
    for s in ("ICE", "vector"):
        v = [facts[k][f"found {s}"] for k in keys if f"found {s}" in facts[k]]
        row[f"found {s}"] = round(sum(v) / len(v), 4) if v else None
    return row


def points(hs):
    """{share: {"h|family": "h|ask"}} of the four points."""
    at = {sh: {} for sh in U.SHARES}
    for h in hs:
        for sh, by in json.loads((U.FP / h / "points-map.json").read_text()).items():
            at[sh].update({f"{h}|{fam}": f"{h}|{ask}" for fam, ask in by.items()})
    return at


def followed(obs, hs):
    at = points(hs)
    fams = [f for f in at["25"] if all(f in at[p] and all((s, at[p][f]) in obs for s in U.LED) for p in U.SHARES)]
    graded = [s for s in (*U.LED, *U.MEMORY.values()) if all((s, at[p][f]) in obs for f in fams for p in U.SHARES)]
    return dict(first_point=len(at["25"]), followed=len(fams),
                **{s: {p: round(sum(obs[(s, at[p][f])]["m1"] for f in fams) / len(fams), 4) for p in U.SHARES} for s in graded})


def moves(obs, hs, facts):
    at, out = points(hs), {}
    for s in U.LED:
        c = defaultdict(int)
        for a, b in zip(U.SHARES, U.SHARES[1:]):
            for f in set(at[a]) & set(at[b]):
                x, y = at[a][f], at[b][f]
                if (s, x) in obs and (s, y) in obs:
                    same = "same key" if facts[x]["key"] == facts[y]["key"] else "key changed"
                    was, now = obs[(s, x)]["m1"], obs[(s, y)]["m1"]
                    c["right" if was else "wrong", same] += 1
                    c["lost" if was and not now else "regained" if now and not was else "stayed", same] += 1
        out[s] = {f"{k}, {same}": c[k, same] for same in ("same key", "key changed") for k in ("right", "lost", "wrong", "regained")}
    return out


def old_value(obs, facts):
    wrong, first = wrong_month_keys(), {}
    asks = [k for k in facts if facts[k].get("updated") and k not in wrong]
    for k in asks:
        turn = int(U.ID.match(k.split("|", 1)[1]).group(2))
        if U.family(k) not in first or turn < first[U.family(k)][0]:
            first[U.family(k)] = (turn, k)
    flags = {x: dict(o, old=float(bool(o["outdated"]) and not o["m1"])) for x, o in obs.items()}
    return {name: U.cut(flags, keys, "old") for name, keys in (("every ask after a change", asks), ("first ask after a change", [k for _, k in first.values()]))}


def estimators(hs):
    out = {}
    for name, undated, dated in (("vector", "bare_vector", "bare_dated"), ("long context", "long_context", "long_dated")):
        for label, cond in (("no dates", undated), ("dates", dated)):
            fams = defaultdict(list)
            for h in hs:
                own = U.per_question(U.FINAL / f"grade-{h}")
                base = own if cond == undated else U.per_question(U.FINAL / f"grade-dated-{h}")
                for ask, q in own.items():
                    a, b = q["outcomes"].get("full_default"), ((base.get(ask) or {}).get("outcomes") or {}).get(cond)
                    if a and b and a.get("m1") is not None and b.get("m1") is not None:
                        fams[U.family(f"{h}|{ask}")].append(a["m1"] - b["m1"])
            per_ask = lambda g: sum(map(sum, g)) / sum(map(len, g))
            per_question = lambda g: sum(sum(v) / len(v) for v in g) / len(g)
            g = list(fams.values())
            out[f"{name}, {label}"] = dict(asks=sum(map(len, g)), questions=len(g), **{
                n: dict(diff=round(f(g), 4), ci95=U.boot(fams, f)) for n, f in (("per ask", per_ask), ("per question", per_question))})
    return out


def building(h):
    """How a real history's questions were made: ledger entries two writers found and agreed on, questions written, dropped in review."""
    d = ROOT / ("logs/z2-questions-final/B" if h == "B" else f"logs/final-questions/{h}")
    load = lambda name: json.loads((d / name).read_text())
    fams, review = load("families.json"), load("review-decisions.json")
    ledger = json.loads(W_LEDGER.read_text()) if h == "B" else load("ledger.json")
    kept = {f["id"] if isinstance(f, dict) else f for f in fams["kept"]}
    dropped = {f.get("family") or f.get("id") if isinstance(f, dict) else f for f in review["drop"]}
    entries = (ledger or {}).get("entries")
    return dict(entries=len(entries) if entries else None, agreed=sum(e["status"] == "verified" for e in entries) if entries else None,
                kept_by_code=len(fams["kept"]), rejected_by_code=len(fams["rejected"]), dropped_in_review=len(dropped & kept))


def unit(by_history, hs, base="vs_vector"):
    d = [by_history[h][base]["diff"] for h in hs]
    half = T975[len(d) - 1] * statistics.stdev(d) / len(d) ** 0.5
    m = statistics.mean(d)
    return dict(histories=len(d), diff=round(m, 4), ci95=[round(m - half, 4), round(m + half, 4)])


def markdown(res):
    pc = lambda x: "—" if x is None else f"{100 * x:.1f}"
    d = lambda t: "—" if not t or not t["ci95"] else f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]"
    out = ["# Breakdowns of full LSREP", "", "Written by `experiments/final/breakdowns.py`; do not edit by hand. Exploratory: every score was known.", ""]
    for part, first in (("so_far", "tokens read when asked"), ("speaker", "evidence said by")):
        for g, rows in res[part].items():
            out += [f"## {g}, by {first}", "", f"| {first} | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |", "|" + "---|" * 10]
            out += [f"| {n} | {r['observations']} | {r['families']} | {pc(r['ICE'])} | {pc(r['vector'])} | {pc(r['long context'])} | {d(r['vs_vector'])} | {d(r['vs_long'])} | "
                    f"{pc(r['found ICE'])} | {pc(r['found vector'])} |" for n, r in rows.items()] + [""]
    out += ["## The key's exact words in the prompt", "", "| suite | asks | ICE | vector |", "|---|---|---|---|"]
    out += [f"| {g} | {r['asks']} | {pc(r['ICE'])} | {pc(r['vector'])} |" for g, r in res["quotes"].items()] + [""]
    out += ["## What a piece is", "", "| system | pieces seen | median tokens | mean tokens | from one turn | mean turns |", "|---|---|---|---|---|---|"]
    out += [f"| {s} | {r['pieces']} | {r['median_tokens']} | {r['mean_tokens']} | {pc(r['one_turn'])} | {r['mean_turns']} |" for s, r in res["pieces"].items()] + [""]
    out += ["## The same questions at all four points", "", "| suite | questions | system | 25% | 50% | 75% | 100% |", "|---|---|---|---|---|---|---|"]
    out += [f"| {g} | {r['followed']} of {r['first_point']} | {s} | " + " | ".join(pc(r[s][p]) for p in U.SHARES) + " |" for g, r in res["followed"].items() for s in r if s in U.SYSTEMS] + [""]
    out += ["## Right answers lost, wrong ones regained", "", "| suite | system | lost, same key | lost, key changed | regained, same key | regained, key changed |", "|---|---|---|---|---|---|"]
    out += [f"| {g} | {s} | " + " | ".join(f"{r[f'{a}, {k}']} of {r[f'{b}, {k}']}" for a, b in (("lost", "right"), ("regained", "wrong")) for k in ("same key", "key changed")) + " |"
            for g, t in res["moves"].items() for s, r in t.items()] + [""]
    out += ["## The replaced value given as current", "", "| suite | asks | n | ICE | vector | long context | ICE − vector | ICE − long context |", "|" + "---|" * 8]
    out += [f"| {g} | {n} | {r['observations']} | {pc(r['ICE'])} | {pc(r['vector'])} | {pc(r['long context'])} | {d(r['vs_vector'])} | {d(r['vs_long'])} |" for g, t in res["old_value"].items() for n, r in t.items()] + [""]
    out += ["## Registered questions, two weightings", "", "| suite | ICE minus | asks | questions | per ask | per question |", "|---|---|---|---|---|---|"]
    out += [f"| {g} | {n} | {r['asks']} | {r['questions']} | {d(r['per ask'])} | {d(r['per question'])} |" for g, t in res["estimators"].items() for n, r in t.items()] + [""]
    out += [f"Vector search's pieces that are the user's own messages: real {pc(res['vector_pieces_from_the_user']['real'])}, synthetic {pc(res['vector_pieces_from_the_user']['synthetic'])}.", ""]
    out += ["## How the real histories' questions were made", "", "| history | ledger entries | both writers agree | questions kept by the code checks | rejected by them | dropped in review |", "|---|---|---|---|---|---|"]
    out += [f"| {h} | {r['entries'] or '—'} | {r['agreed'] or '—'} | {r['kept_by_code']} | {r['rejected_by_code']} | {r['dropped_in_review']} |" for h, r in res["building"].items()] + [""]
    out += ["Registered questions whose evidence lies beyond the window: " + ", ".join(f"{g} {n}" for g, n in res["registered_beyond_window"].items()) + ".", ""]
    out += ["## The history as the unit, ICE minus vector", "", "| suite | histories | mean of the histories' differences |", "|---|---|---|"]
    out += [f"| {g} | {r['histories']} | {d(r)} |" for g, r in res["unit"].items()] + [""]
    out += ["## Same verdict, ICE and vector", "", "| history | asks | same verdict | both wrong |", "|---|---|---|---|"]
    out += [f"| {h} | {r['asks']} | {r['same']} | {r['both_wrong']} |" for h, r in res["same_verdict"].items()]
    return "\n".join(out) + "\n"


def main():
    facts, pieces = collect()
    obs, res = {}, {k: {} for k in ("so_far", "speaker", "quotes", "followed", "moves", "old_value")}
    for hs in (U.REAL, U.PRIVATE, U.SYNTHETIC):
        o, f, _ = U.observations(hs)
        obs.update(o)
        for k, v in f.items():
            facts[k].update(v)
    union = json.loads((U.OUT / "UNION.json").read_text())
    by_history = {h: r for s in ("six people", "private", "synthetic") for h, r in union[s]["by_history"].items()}
    for g, hs in {**GROUPS, "all 19 histories": ALL}.items():
        mine = {k: f for k, f in facts.items() if k.split("|")[0] in hs}
        res["so_far"][g] = {(f"under {hi}K" if not lo else f"over {lo}K" if hi > 5000 else f"{lo}K to {hi}K"): led(obs, keys, facts) for lo, hi in BINS
                            if len(keys := [k for k, f in mine.items() if lo * 1000 <= f["so_far"] < hi * 1000]) >= U.MIN_CELL}
        res["speaker"][g] = {name: led(obs, keys, facts) for name, role in (("the user", "user"), ("the assistant", "assistant"), ("both", "assistant+user"))
                             if len(keys := [k for k, f in mine.items() if f.get("speaker") == role]) >= U.MIN_CELL}
        q = [f for f in mine.values() if "quote ICE" in f and "quote vector" in f]
        if q and g != "all 19 histories":
            res["quotes"][g] = dict(asks=len(q), **{s: round(sum(f[f"quote {s}"] for f in q) / len(q), 4) for s in ("ICE", "vector")})
        res["followed"][g], res["moves"][g], res["old_value"][g] = followed(obs, hs), moves(obs, hs, facts), old_value(obs, mine)
    res["pieces"] = {s: dict(pieces=len(p["turns"]), median_tokens=statistics.median(p["tokens"]) if p["tokens"] else None, mean_tokens=round(statistics.mean(p["tokens"])) if p["tokens"] else None,
                             one_turn=round(sum(x == 1 for x in p["turns"]) / len(p["turns"]), 4), mean_turns=round(statistics.mean(p["turns"]), 2)) for s, p in pieces.items()}
    res["vector_pieces_from_the_user"] = {k.split()[1]: round(sum(v) / len(v), 4) for k, v in pieces["vector"].items() if k.startswith("user ")}
    res["building"] = {h: building(h) for h in U.REAL + U.PRIVATE}
    res["registered_beyond_window"] = {g: sum(q.get("window") == "out" for h in GROUPS[g] for q in U.per_question(U.FINAL / f"grade-{h}").values()) for g in ("synthetic", "private")}
    res["estimators"] = {"synthetic": estimators(U.SYNTHETIC), "private": estimators(U.PRIVATE)}
    res["unit"] = {g: unit(by_history, GROUPS[g]) for g in ("six people", "private", "synthetic")}
    both = lambda h: [(obs[("ICE", k)]["m1"], obs[("vector", k)]["m1"]) for k in facts if k.startswith(h + "|") and ("ICE", k) in obs and ("vector", k) in obs]
    res["same_verdict"] = {h: dict(asks=len(p), same=sum(a == b for a, b in p), both_wrong=sum(not a and not b for a, b in p)) for h in ALL for p in [both(h)]}
    (U.OUT / "BREAKDOWNS.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "BREAKDOWNS.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
