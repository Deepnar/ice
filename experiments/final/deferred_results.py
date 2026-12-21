"""The deferred runs' results (Z4, maintainer 2026-12-20; docs/DEFERRED_RUNS.md): one set-up of its own, never mixed with FINAL's.

Reader Qwen4 35B A3B with low thinking (OpenRouter), judge GLM 5.3 Flash with low thinking, right/wrong only (`--verdicts-only`: no claim
checks); the no-memory controls graded apart (`--controls-only`, section 8). Six people (public), plus the synthetic S9. Every rate is per answer with ungraded answers left out and counted (FLAG
above 5%, as ALL_RESULTS); every interval a 95% family bootstrap (a question family resampled whole across its asks and points,
all_results.cluster_interval); every paired difference on the asks both sides answered, with an exact McNemar p. Mean prompt tokens beside
each score (the reader's own count).

    uv run --no-sync python experiments/final/deferred_results.py    # results/DEFERRED_QWEN_GLM.{json,md}
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.all_results import cluster_interval as _cluster_interval  # noqa: E402


def cluster_interval(per_family):
    """all_results.cluster_interval with the families in a fixed order: the asks here often come out of a set, and the seeded
    bootstrap draws by position, so an unsorted dict gave a slightly different interval on every run (TRAPS 184)."""
    return _cluster_interval(dict(sorted(per_family.items())))

RUN = ROOT / "logs/final-run-main"
OUT = ROOT / "experiments/final/results/DEFERRED_QWEN_GLM"
SIX = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
SYSTEMS = {"full_default": "ICE", "bare_dated": "vector search", "amem": "A-Mem", "mem0": "Mem0", "graphiti": "Graphiti"}
PARTS = {"full_default_b2000": "ICE as shipped", "warm_vector_b2000": "meaning search, reranked",
         "meaning_norerank_fetch_b2000": "meaning search, not reranked", "add_1_bm25_b2000": "meaning + keywords, not reranked",
         "add_2_rerank_b2000": "small version (meaning + keywords + reranker)", "add_3_codex_b2000": "small + facts (codex)",
         "base_plus_gate_b2000": "small + fetch decision", "base_plus_temporal_b2000": "small + time search",
         "base_plus_maintenance_b2000": "small + standing notes and merges", "full_b2000": "small + everything"}
SMALL = "add_2_rerank_b2000"
# Each part's step: (version, minus version, what the difference measures)
STEPS = [("warm_vector_b2000", "meaning_norerank_fetch_b2000", "the reranker, on meaning search alone"),
         ("add_1_bm25_b2000", "meaning_norerank_fetch_b2000", "keywords, without the reranker"),
         ("add_2_rerank_b2000", "add_1_bm25_b2000", "the reranker, on meaning + keywords"),
         ("add_2_rerank_b2000", "warm_vector_b2000", "keywords, with the reranker"),
         *[(c, SMALL, f"{PARTS[c].removeprefix('small + ')} added") for c in
           ("add_3_codex_b2000", "base_plus_gate_b2000", "base_plus_temporal_b2000", "base_plus_maintenance_b2000", "full_b2000")],
         ("full_default_b2000", "full_b2000", "ICE as shipped against small + everything (should be ~0)"),
         ("full_default_b2000", SMALL, "everything ICE ships, beyond the small version")]


def family(ask):
    return ask.split("@", 1)[0]


def load(grades, answers, history, keep=None):
    """{(history, condition, ask): (correct, partial-or-correct, prompt tokens, prompt sha)} and Counter of ungraded per condition."""
    graded = json.loads((RUN / grades / "grades.json").read_text())["graded"]
    index = json.loads((RUN / answers / "index.json").read_text())["index"]
    tokens = {}
    for line in (RUN / answers / "answers.jsonl").read_text().splitlines():
        if line.strip():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            tokens[r["prompt_sha256"]] = (r.get("usage") or {}).get("prompt_tokens")
    out, ungraded = {}, Counter()
    for key, v in graded.items():
        cond, ask = key.split("|", 1)
        if keep and cond not in keep:
            continue
        if v.get("status") != "graded":
            ungraded[cond] += 1
            continue
        sha = index.get(key)
        out[(history, cond, ask)] = (v["grade"] == "correct", v["grade"] in ("correct", "partial"), tokens.get(sha), sha)
    return out, ungraded


def rate(cells, i=0):
    fam = defaultdict(list)
    for (h, _, ask), v in cells.items():
        fam[family(ask)].append(int(v[i]))
    n = sum(len(x) for x in fam.values())
    return dict(n=n, rate=round(sum(map(sum, fam.values())) / n, 4) if n else None, ci95=cluster_interval(fam) if n else None)


def mcnemar(b, c):
    n = b + c
    if not n:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)        # exact, never rounded to 0


def paired(a, b, i=0):
    """a minus b on the asks both answered (a, b: {(history, ask): cell})."""
    common = sorted(set(a) & set(b))
    fam = defaultdict(list)
    for k in common:
        fam[family(k[1])].append(int(a[k][i]) - int(b[k][i]))
    better = sum(1 for k in common if a[k][i] and not b[k][i])
    worse = sum(1 for k in common if b[k][i] and not a[k][i])
    same_prompt = sum(1 for k in common if a[k][3] and a[k][3] == b[k][3])
    return dict(n=len(common), families=len(fam), diff=round(sum(map(sum, fam.values())) / len(common), 4) if common else None,
                ci95=cluster_interval(fam), p=mcnemar(better, worse), better=better, worse=worse, same_prompt=same_prompt)


def by(cells, cond, people=SIX):
    return {(h, a): v for (h, c, a), v in cells.items() if c == cond and h in people}


def tokens(cells):
    t = [v[2] for v in cells.values() if v[2]]
    return round(sum(t) / len(t)) if t else None


def pv(p):
    return f"{p:.2g}"


def pct(x):
    return "—" if x is None else f"{100 * x:.1f}"


def ci(p, signed=False):
    if not p:
        return "—"
    f = "{:+.1f}" if signed else "{:.1f}"
    return f"[{f.format(100 * p[0])}, {f.format(100 * p[1])}]"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


CONTROLS = {("real", "full_default"): "ICE", ("vecctl", "bare_dated"): "vector search", ("amem", "amem"): "A-Mem",
            ("mem0", "mem0"): "Mem0", ("graphiti", "graphiti"): "Graphiti", ("l2k", "full_b2000"): "ICE at 2K",
            ("vecctl", "bare_dated_b2000"): "vector search at 2K"}
CONTROL_PAIRS = (("ICE", "vector search"), ("ICE", "A-Mem"), ("ICE", "Mem0"), ("ICE", "Graphiti"), ("ICE at 2K", "vector search at 2K"))


def controls():
    """Section 8: the ctl-<step>-<person> folders of run_final.last_stages (grade.py --controls-only). Verdict A: the reply with
    memory is better; B: the recent-only reply is better (grade.controls normalises both orders to that orientation)."""
    v = defaultdict(dict)
    for (step, cond), name in CONTROLS.items():
        for h in SIX:
            for key, verdict in json.loads((RUN / f"ctl-{step}-{h}" / "grades.json").read_text())["controls"].items():
                c, ask = key.split("|", 1)
                if c == cond and verdict != "pending":
                    v[name][ask] = verdict
    one = lambda per: dict(rate=round(sum(per.values()) / len(per), 4), ci95=cluster_interval({k: [x] for k, x in per.items()}))
    systems = {}
    for name, d in v.items():
        sc = {a: (x == "A") - (x == "B") for a, x in d.items()}
        systems[name] = dict(n=len(d), better=one({a: int(x == "A") for a, x in d.items()}), worse=one({a: int(x == "B") for a, x in d.items()}),
                             tie=round(sum(x in ("tie", "tie_or_split") for x in d.values()) / len(d), 4),
                             same_reply=sum(x == "same_reply" for x in d.values()), net=one(sc))
    paired_ = {}
    for a, b in CONTROL_PAIRS:
        common = sorted(set(v[a]) & set(v[b]))
        w = {k: [int(v[a][k] == "B") - int(v[b][k] == "B")] for k in common}
        n_ = {k: [((v[a][k] == "A") - (v[a][k] == "B")) - ((v[b][k] == "A") - (v[b][k] == "B"))] for k in common}
        paired_[(a, b)] = dict(n=len(common), worse=round(sum(x[0] for x in w.values()) / len(common), 4), worse_ci95=cluster_interval(w),
                               net=round(sum(x[0] for x in n_.values()) / len(common), 4), net_ci95=cluster_interval(n_))
    fetched = total = 0
    for h in SIX:
        for f in (RUN / f"local-read-real-{h}" / "units" / "full_default").glob("*.json"):
            u = json.loads(f.read_text())
            if u["ask"].get("kind") == "control":
                total += 1
                fetched += bool(((u.get("stage") or {}).get("gate") or {}).get("final_retrieve"))
    out = dict(systems=systems, paired={f"{a} minus {b}": d for (a, b), d in paired_.items()}, ice_fetched=fetched, ice_controls=total)
    return out, [], paired_


def main():
    res, md = {}, ["# Deferred runs: Qwen4 reader, GLM judge (Z4, 20 Dec 2026)", "",
                   "**Its own set-up, never mixed with FINAL's Muse numbers.** Reader Qwen4 35B A3B, low thinking; judge GLM 5.3 Flash, low "
                   "thinking (92.1% agreement with the human verdicts, round 4: MINI_JUDGE_GLM.json); right/wrong only, no claim checks. Six "
                   "people (public) and synthetic S9. Per answer, ungraded left out and counted; 95% intervals resample question families "
                   "whole; paired differences on the same asks, exact McNemar p. Generated by `deferred_results.py`.", ""]

    # ---------- 1. six people, five systems ----------
    six, ung = {}, Counter()
    for h in SIX:
        for k in ("real", "mem0", "amem", "graphiti"):
            cells, u = load(f"vgrade-{k}-{h}", f"dfr-answers-{k}-{h}", h, keep=set(SYSTEMS))
            six.update(cells)
            ung.update(u)
    rows, res["six"] = [], {}
    for c, name in SYSTEMS.items():
        cells = {k: v for k, v in six.items() if k[1] == c}
        r = dict(correct=rate(cells), credited=rate(cells, 1), tokens=tokens(cells), ungraded=ung[c])
        r["ungraded_share"] = round(ung[c] / (r["correct"]["n"] + ung[c]), 4)
        res["six"][name] = r
        rows.append([name, r["correct"]["n"], pct(r["correct"]["rate"]), ci(r["correct"]["ci95"]), pct(r["credited"]["rate"]),
                     ci(r["credited"]["ci95"]), r["tokens"], f"{ung[c]} ({pct(r['ungraded_share'])}%)" + (" FLAG" if r["ungraded_share"] > .05 else "")])
    md += ["## 1. Six people, five systems (all asks, all points)", ""] + table(
        ["system", "answers", "% correct", "95% CI", "% correct or partial", "95% CI", "prompt tokens", "ungraded"], rows) + [""]
    rows, res["six_by_person"] = [], {}
    for h in SIX:
        res["six_by_person"][h] = {SYSTEMS[c]: rate({k: v for k, v in six.items() if k[0] == h and k[1] == c}) for c in SYSTEMS}
        rows.append([h] + [pct(res["six_by_person"][h][SYSTEMS[c]]["rate"]) for c in SYSTEMS])
    md += ["Per person, % correct:", ""] + table(["person", *SYSTEMS.values()], rows) + [""]
    rows, res["six_paired"] = [], {}
    pairs = [("full_default", c) for c in SYSTEMS if c != "full_default"] + [("amem", "bare_dated"), ("bare_dated", "mem0")]
    for a, b in pairs:
        p = paired(by(six, a), by(six, b))
        res["six_paired"][f"{SYSTEMS[a]} - {SYSTEMS[b]}"] = p
        per = [round(100 * paired(by(six, a, (h,)), by(six, b, (h,)))["diff"], 1) for h in SIX]
        rows.append([f"{SYSTEMS[a]} − {SYSTEMS[b]}", p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True), pv(p["p"]),
                     f"{p['better']}/{p['worse']}", min(per), max(per)])
    md += ["Paired, % correct, same asks:", ""] + table(
        ["difference", "asks", "points", "95% CI", "McNemar p", "only a right / only b right", "lowest person", "highest person"], rows) + [""]

    # whose words the evidence is, as breakdowns.py splits the Muse set-up (the speaker of the cited turns; questions with evidence only)
    from experiments.final import evidence_found as E
    from experiments.final import retrieval_at_k as RK
    speaker = {}
    for h in SIX:
        for ask, o in E.keys(h).items():
            cites = [c for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None]
            if RK.cited(o) and not o.get("expected_abstention"):
                speaker[(h, ask)] = "+".join(sorted({str(c.get("role")) for c in cites}))
    res["six_speaker"], rows = {}, []
    for name, role in (("the user", "user"), ("the assistant", "assistant"), ("both", "assistant+user")):
        keep = lambda d: {k: v for k, v in d.items() if speaker.get(k) == role}
        p = paired(keep(by(six, "full_default")), keep(by(six, "bare_dated")))
        res["six_speaker"][name] = p
        rows.append([name, p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True), pv(p["p"])])
    md += ["ICE − vector search by whose words the evidence is (Qwen set-up, the Muse split in BREAKDOWNS):", ""] + table(
        ["evidence said by", "asks", "points", "95% CI", "McNemar p"], rows) + [""]

    # ---------- 2. replication against FINAL's Muse reader and Muse judge ----------
    muse = {}
    for h in SIX:
        muse.update(load(f"grade-real-{h}", f"cloud-answers-real-{h}", h, keep={"full_default", "bare_dated"})[0])
    rows, res["replication"] = [], {}
    for c in ("full_default", "bare_dated"):
        m, q = by(muse, c), by(six, c)
        common = set(m) & set(q)
        agree = sum(m[k][0] == q[k][0] for k in common) / len(common)
        rm, rq = rate({(k[0], c, k[1]): m[k] for k in common}), rate({(k[0], c, k[1]): q[k] for k in common})
        res["replication"][SYSTEMS[c]] = dict(n=len(common), muse=rm, qwen_glm=rq, same_verdict=round(agree, 4))
        rows.append([SYSTEMS[c], len(common), f"{pct(rm['rate'])} {ci(rm['ci95'])}", f"{pct(rq['rate'])} {ci(rq['ci95'])}", pct(agree)])
    for name, cells in (("Muse / Muse", muse), ("Qwen4 / GLM", six)):
        common = set(by(muse, "full_default")) & set(by(muse, "bare_dated")) & set(by(six, "full_default")) & set(by(six, "bare_dated"))
        p = paired({k: v for k, v in by(cells, "full_default").items() if k in common}, {k: v for k, v in by(cells, "bare_dated").items() if k in common})
        res["replication"][f"ICE - vector, {name}"] = p
        # a fraction like every other rate in this file (published_scores reads a float in [-1, 1] as one: CIRCUIT's -0.4 points
        # printed as -40.0 when this was stored in points, 2026-12-20)
        per = {h: round(paired({k: v for k, v in by(cells, "full_default").items() if k in common and k[0] == h},
                               {k: v for k, v in by(cells, "bare_dated").items() if k in common and k[0] == h})["diff"], 4) for h in SIX}
        res["replication"][f"ICE - vector per person, {name}"] = per
        rows.append([f"ICE − vector, {name}", p["n"], f"{100 * p['diff']:+.1f} {ci(p['ci95'], True)}", f"p {pv(p['p'])}",
                     " ".join(f"{h} {100 * v:+.1f}" for h, v in per.items())])
    md += ["## 2. Same asks, FINAL's set-up (Muse reader, Muse judge) against this one", ""] + table(
        ["", "asks", "Muse / Muse", "Qwen4 / GLM", "same verdict % / per person"], rows) + [""]

    # ---------- 3. four points ----------
    # each family's ask at each point, as union.py's four-point table takes it (points-map.json): an original ask that falls on a point
    # counts there. Until 2026-12-20 this read the "point" tag of asks-union.json, which only the asks ADDED at a point carry, so 25%
    # held 39 of the six people's asks instead of every family asked by then, and these rows did not match the union's.
    point = {}
    for h in SIX:
        for share, fam_ask in json.loads((ROOT / f"logs/final-fourpoint/{h}/points-map.json").read_text()).items():
            for ask in fam_ask.values():
                if (h, ask) in point:
                    raise SystemExit(f"{h} {ask}: one ask at two points ({point[(h, ask)]}%, {share}%)")
                point[(h, ask)] = int(share)
    rows, res["four_points"] = [], {}
    for name, cells, conds in (("Muse / Muse", muse, ("full_default", "bare_dated")), ("Qwen4 / GLM", six, tuple(SYSTEMS))):
        for c in conds:
            cell = {}
            for p in (25, 50, 75, 100):
                cell[p] = rate({k: v for k, v in cells.items() if k[1] == c and point.get((k[0], k[2])) == p})
            res["four_points"][f"{SYSTEMS[c]}, {name}"] = cell
            rows.append([f"{SYSTEMS[c]}, {name}"] + [f"{pct(cell[p]['rate'])} {ci(cell[p]['ci95'])} (n {cell[p]['n']})" for p in (25, 50, 75, 100)])
    for name, cells in (("Muse / Muse", muse), ("Qwen4 / GLM", six)):
        row = [f"ICE − vector, {name}"]
        for p in (25, 50, 75, 100):
            d = paired({k: v for k, v in by(cells, "full_default").items() if point.get(k) == p},
                       {k: v for k, v in by(cells, "bare_dated").items() if point.get(k) == p})
            res["four_points"][f"ICE - vector at {p}, {name}"] = d
            row.append(f"{100 * d['diff']:+.1f} {ci(d['ci95'], True)}")
        rows.append(row)
    md += ["## 3. Four points of the history (the re-asks at 25/50/75/100%)", "",
           "Only the asks re-asked at the four points; the six people's original asks carry no point.", ""] + table(
        ["", "25%", "50%", "75%", "100%"], rows) + [""]

    # ---------- 4. ICE's parts at a real 2K ----------
    parts, pung = {}, Counter()
    for h in SIX:
        cells, u = load(f"vgrade-parts2k-{h}", f"dfr-answers-parts2k-{h}", h)
        parts.update(cells)
        pung.update(u)
    # the unit x reranker square (outside review, 2026-12-20): plain vector search over single messages at 2K, not reranked (the 2K pair's
    # own run) and reranked by ICE's reranker (vector_rerank_2k.py), on the same last-point asks as the build-up
    asks = {(h, a) for (h, _, a) in parts}
    for h in SIX:
        cells, _ = load(f"vgrade-l2k-{h}", f"dfr-answers-l2k-{h}", h, keep={"bare_dated_b2000"})
        parts.update({k: v for k, v in cells.items() if (k[0], k[2]) in asks})
        cells, u = load(f"vgrade-vrr2k-{h}", f"dfr-answers-vrr2k-{h}", h)
        parts.update(cells)
        pung.update(u)
    square = {"bare_dated_b2000": "messages, not reranked", "bare_dated_rerank_b2000": "messages, reranked",
              "meaning_norerank_fetch_b2000": "exchanges, not reranked", "warm_vector_b2000": "exchanges, reranked"}
    res["unit_square"] = {"cells": {}, "steps": {}}
    for c, name in square.items():
        cells = {k: v for k, v in parts.items() if k[1] == c}
        res["unit_square"]["cells"][name] = dict(correct=rate(cells), tokens=tokens(cells), ungraded=pung[c])
    for a_, b_, what in (("bare_dated_rerank_b2000", "bare_dated_b2000", "the reranker, on messages"),
                         ("warm_vector_b2000", "meaning_norerank_fetch_b2000", "the reranker, on exchanges"),
                         ("meaning_norerank_fetch_b2000", "bare_dated_b2000", "exchanges against messages, not reranked"),
                         ("warm_vector_b2000", "bare_dated_rerank_b2000", "exchanges against messages, reranked"),
                         ("add_2_rerank_b2000", "bare_dated_rerank_b2000", "small version against messages, reranked"),
                         ("full_default_b2000", "bare_dated_rerank_b2000", "ICE as shipped against messages, reranked")):
        res["unit_square"]["steps"][what] = paired(by(parts, a_), by(parts, b_))
    rows = [[n, f"{pct(v['correct']['rate'])} {ci(v['correct']['ci95'])}", v["correct"]["n"], v["tokens"], v["ungraded"]]
            for n, v in res["unit_square"]["cells"].items()]
    md += ["## 4b. What is stored x whether it is reranked, at 2K (six people, last-point asks)", ""] + table(
        ["version", "% correct", "answers", "prompt tokens", "ungraded"], rows) + [""]
    rows = [[w, q["n"], f"{100 * q['diff']:+.1f}", ci(q["ci95"], True), pv(q["p"])] for w, q in res["unit_square"]["steps"].items()]
    md += table(["step", "asks", "points", "95% CI", "McNemar p"], rows) + [""]
    rows, res["parts_2k"] = [], {}
    for c, name in PARTS.items():
        cells = {k: v for k, v in parts.items() if k[1] == c}
        r = dict(correct=rate(cells), credited=rate(cells, 1), tokens=tokens(cells), ungraded=pung[c])
        res["parts_2k"][name] = r
        same = paired(by(parts, c), by(parts, SMALL))["same_prompt"] if c != SMALL else None
        rows.append([name, r["correct"]["n"], pct(r["correct"]["rate"]), ci(r["correct"]["ci95"]), pct(r["credited"]["rate"]), r["tokens"],
                     pung[c], "—" if same is None else f"{same}/{paired(by(parts, c), by(parts, SMALL))['n']}"])
    md += ["## 4. ICE's parts at a real 2,000-token budget (six people, last-point questions)", ""] + table(
        ["version", "answers", "% correct", "95% CI", "% correct or partial", "prompt tokens", "ungraded", "prompt identical to small"], rows) + [""]
    rows, res["parts_2k_steps"] = [], {}
    for a, b, what in STEPS:
        p = paired(by(parts, a), by(parts, b))
        res["parts_2k_steps"][f"{PARTS[a]} - {PARTS[b]}"] = dict(p, what=what)
        rows.append([what, f"{PARTS[a]} − {PARTS[b]}", p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True), pv(p["p"]),
                     f"{p['better']}/{p['worse']}", p["same_prompt"]])
    # the smallest paired difference these steps could detect, at 80% power and 5% two-sided: 2.8 standard errors, each standard error
    # read from the step's own family-bootstrap interval (half-width / 1.96). Steps whose prompts are identical are left out.
    widths = sorted(2.8 * (q["ci95"][1] - q["ci95"][0]) / (2 * 1.96) for q in res["parts_2k_steps"].values()
                    if q.get("ci95") and q["ci95"][1] > q["ci95"][0])
    res["parts_2k_detectable"] = dict(steps=len(widths), low=round(widths[0], 4), median=round(widths[len(widths) // 2], 4),
                                      high=round(widths[-1], 4))
    md += [f"Smallest difference a step could detect (80% power, 2.8 standard errors from its own interval): median "
           f"{100 * res['parts_2k_detectable']['median']:.1f} points, {100 * widths[0]:.1f} to {100 * widths[-1]:.1f} over {len(widths)} steps.", ""]
    ice32 = {(h, a): v for (h, c, a), v in six.items() if c == "full_default"}
    p = paired(by(parts, "full_default_b2000"), ice32)
    res["parts_2k_steps"]["ICE at 2K - ICE at full budget"] = p
    rows.append(["what 2K costs ICE", "ICE at 2K − ICE as shipped (full budget, section 1)", p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True),
                 pv(p["p"]), f"{p['better']}/{p['worse']}", p["same_prompt"]])
    vec32 = {(h, a): v for (h, c, a), v in six.items() if c == "bare_dated"}
    p = paired(by(parts, "full_default_b2000"), vec32)
    res["parts_2k_steps"]["ICE at 2K - vector at full budget"] = p
    rows.append(["ICE at 2K against vector at full budget", "ICE at 2K − vector search (section 1)", p["n"], f"{100 * p['diff']:+.1f}",
                 ci(p["ci95"], True), pv(p["p"]), f"{p['better']}/{p['worse']}", p["same_prompt"]])
    for c in ("bare_dated", "amem", "mem0", "graphiti"):
        other = {(h, a): v for (h, cc, a), v in six.items() if cc == c}
        p = paired(by(parts, "full_default_b2000"), other)
        res["parts_2k_steps"][f"ICE at 2K - {SYSTEMS[c]}"] = dict(p, tokens=tokens({k: v for k, v in six.items() if k[1] == c}))
        if c != "bare_dated":
            rows.append([f"ICE at 2K against {SYSTEMS[c]} (~{res['parts_2k_steps'][f'ICE at 2K - {SYSTEMS[c]}']['tokens']:,} prompt tokens)",
                         f"ICE at 2K − {SYSTEMS[c]} (section 1)", p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True), pv(p["p"]),
                         f"{p['better']}/{p['worse']}", p["same_prompt"]])
    md += ["Each part's step, paired, % correct:", ""] + table(
        ["what it measures", "difference", "asks", "points", "95% CI", "McNemar p", "only first right / only second", "same prompt"], rows) + [""]

    # ---------- 5. S9 reranker row without the lost rescue ----------
    s9, s9u = load("vgrade-s9fix", "dfr-answers-s9fix", "S9")
    empty = {a["id"] for a in json.loads((ROOT / "logs/final-fourpoint/S9/asks-s9fix.json").read_text())}
    full, fix = by(s9, "full", ("S9",)), by(s9, "loo_rerank_fetch", ("S9",))
    res["s9"] = dict(ungraded=dict(s9u), whole=rate({("S9", "full", k[1]): v for k, v in full.items()}),
                     fixed=rate({("S9", "f", k[1]): v for k, v in fix.items()}), all=paired(fix, full),
                     read_again=paired({k: v for k, v in fix.items() if k[1] in empty}, {k: v for k, v in full.items() if k[1] in empty}),
                     kept=paired({k: v for k, v in fix.items() if k[1] not in empty}, {k: v for k, v in full.items() if k[1] not in empty}))
    gate = json.loads((ROOT / "experiments/final/results/S9_GATE.json").read_text())
    s = res["s9"]
    md += ["## 5. S9: ICE without its reranker, the lost rescue put back (memory always fetched)", "",
           f"Whole ICE {pct(s['whole']['rate'])}% {ci(s['whole']['ci95'])}, fixed row {pct(s['fixed']['rate'])}% {ci(s['fixed']['ci95'])}; "
           f"ungraded {dict(s9u) or 'none'}.", ""] + table(
        ["", "asks", "fixed − whole", "95% CI", "McNemar p"],
        [["all asks", s["all"]["n"], f"{100 * s['all']['diff']:+.1f}", ci(s["all"]["ci95"], True), pv(s["all"]["p"])],
         [f"the {len(empty)} asks read again", s["read_again"]["n"], f"{100 * s['read_again']['diff']:+.1f}", ci(s["read_again"]["ci95"], True),
          pv(s["read_again"]["p"])],
         ["the rest (reranker off, same read as before)", s["kept"]["n"], f"{100 * s['kept']['diff']:+.1f}", ci(s["kept"]["ci95"], True), pv(s["kept"]["p"])],
         ["FINAL, Muse: reranker off WITH the lost rescue, all", gate["all"]["asks"], f"{100 * gate['all']['diff']:+.1f}", ci(gate["all"]["ci95"], True),
          gate["all"]["p"]],
         ["FINAL, Muse: the asks that still got memory", gate["with_memory"]["asks"], f"{100 * gate['with_memory']['diff']:+.1f}",
          ci(gate["with_memory"]["ci95"], True), gate["with_memory"]["p"]]]) + [""]

    # ---------- 6. the same 2K budget on every ask, and the no-memory floor ----------
    l2k, lung, floor, fung = {}, Counter(), {}, Counter()
    for h in SIX:
        cells, u = load(f"vgrade-l2k-{h}", f"dfr-answers-l2k-{h}", h)
        l2k.update(cells)
        lung.update(u)
        cells, u = load(f"vgrade-floor-{h}", f"dfr-answers-floor-{h}", h)
        floor.update(cells)
        fung.update(u)
    every = {**six, **l2k, **floor}
    rows, res["same_budget"] = [], {}
    names = {"full_default": "ICE, full budget", "bare_dated": "vector search, full budget", "full_b2000": "ICE at 2K",
             "bare_dated_b2000": "vector search at 2K", "amem": "A-Mem", "mem0": "Mem0", "graphiti": "Graphiti",
             "recent_only": "no memory (recent turns only)"}
    for c, name in names.items():
        cells = {k: v for k, v in every.items() if k[1] == c}
        r = dict(correct=rate(cells), credited=rate(cells, 1), tokens=tokens(cells), ungraded=(ung + lung + fung)[c])
        res["same_budget"][name] = r
        rows.append([name, r["correct"]["n"], pct(r["correct"]["rate"]), ci(r["correct"]["ci95"]), pct(r["credited"]["rate"]),
                     f"{r['tokens']:,}" if r["tokens"] else "—", r["ungraded"]])
    md += ["## 6. Six people: the same 2K budget on every ask, and the no-memory floor", "",
           "Every system on the six people's asks, with ICE and vector search also at a 2,000-token memory budget (ICE rebuilt at 2K by "
           "ice_2k.py, vector search's saved ranking cut at 2K), and no memory at all (the recent turns only).", ""] + table(
        ["system", "answers", "% correct", "95% CI", "% correct or partial", "prompt tokens", "ungraded"], rows) + [""]
    rows, res["same_budget_paired"] = [], {}
    for a_, b_ in [("full_b2000", "bare_dated_b2000"), ("full_default", "bare_dated"), ("full_b2000", "full_default"),
                   ("bare_dated_b2000", "bare_dated"), ("full_b2000", "amem"), ("full_b2000", "mem0"), ("full_b2000", "graphiti"),
                   ("bare_dated_b2000", "amem"), ("bare_dated_b2000", "mem0"), ("bare_dated_b2000", "graphiti"),
                   *[(c, "recent_only") for c in ("full_default", "bare_dated", "full_b2000", "bare_dated_b2000", "amem", "mem0", "graphiti")]]:
        p = paired(by(every, a_), by(every, b_))
        fractions = [round(paired(by(every, a_, (h,)), by(every, b_, (h,)))["diff"], 4) for h in SIX]
        per = [round(100 * f, 1) for f in fractions]
        res["same_budget_paired"][f"{names[a_]} - {names[b_]}"] = dict(p, per_person=dict(zip(SIX, fractions)))   # fractions, as above
        rows.append([f"{names[a_]} − {names[b_]}", p["n"], f"{100 * p['diff']:+.1f}", ci(p["ci95"], True), pv(p["p"]),
                     f"{p['better']}/{p['worse']}", min(per), max(per)])
    md += ["Paired, % correct, same asks:", ""] + table(
        ["difference", "asks", "points", "95% CI", "McNemar p", "only first right / only second", "lowest person", "highest person"], rows) + [""]
    rows = []
    for c in ("full_b2000", "bare_dated_b2000", "recent_only"):
        cell = {p_: rate({k: v for k, v in every.items() if k[1] == c and point.get((k[0], k[2])) == p_}) for p_ in (25, 50, 75, 100)}
        res["four_points"][f"{names[c]}, Qwen4 / GLM"] = cell
        rows.append([names[c]] + [f"{pct(cell[p_]['rate'])} {ci(cell[p_]['ci95'])} (n {cell[p_]['n']})" for p_ in (25, 50, 75, 100)])
    row = ["ICE at 2K − vector search at 2K"]
    for p_ in (25, 50, 75, 100):
        d = paired({k: v for k, v in by(every, "full_b2000").items() if point.get(k) == p_},
                   {k: v for k, v in by(every, "bare_dated_b2000").items() if point.get(k) == p_})
        res["four_points"][f"ICE 2K - vector 2K at {p_}, Qwen4 / GLM"] = d
        row.append(f"{100 * d['diff']:+.1f} {ci(d['ci95'], True)}")
    rows.append(row)
    md += ["At the four points (section 3's asks), % correct:", ""] + table(["", "25%", "50%", "75%", "100%"], rows) + [""]
    md += ["## 7. Made-up claims (STORY and NOVEL only)", "", "See CLAIMS_SIDE.md: the claim check over-flags (ALL_RESULTS D2: 94 of 105 decidable "
           "'invented' flags were stated in the conversation), so it is a side table, not a result.", ""]
    # ---------- 8. prompts that need no memory (controls) ----------
    res["controls"], rows, ctl = controls()
    for name, r in res["controls"]["systems"].items():
        rows.append([name, r["n"], pct(r["better"]["rate"]), ci(r["better"]["ci95"]), pct(r["worse"]["rate"]), ci(r["worse"]["ci95"]),
                     pct(r["tie"]), r["same_reply"], f"{100 * r['net']['rate']:+.1f} {ci(r['net']['ci95'], True)}"])
    md += ["## 8. Prompts that need no memory (controls, six people)", "",
           "Each memory's reply to a small-talk or general-knowledge prompt against the reply with recent turns only (no memory), judged "
           "blind in both orders by the same GLM judge (`grade.py --controls-only`); a verdict counts only when both orders agree. "
           f"ICE gave memory to {res['controls']['ice_fetched']} of {res['controls']['ice_controls']} of these prompts (its fetch decision; "
           "the same at 2K). Net: better minus worse, per prompt.", ""]
    md += table(["memory", "prompts", "% better with memory", "95% CI", "% worse with memory", "95% CI", "% tie or split", "same reply",
                 "net (95% CI)"], rows) + [""]
    pr = []
    for (a_, b_), d in ctl.items():
        pr.append([f"{a_} − {b_}", d["n"], f"{100 * d['worse']:+.1f} {ci(d['worse_ci95'], True)}", f"{100 * d['net']:+.1f} {ci(d['net_ci95'], True)}"])
    md += ["Paired on the same prompts (points):", ""] + table(["", "prompts", "worse-with-memory difference", "net difference"], pr) + [""]
    OUT.with_suffix(".json").write_text(json.dumps(res, indent=1) + "\n")
    OUT.with_suffix(".md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
