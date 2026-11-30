"""What experiments/final/report.py does not cover, computed with the same scoring functions:

1. SCA's parts (pre-registration revision 12): per suite and condition, the share of answers failing SCA
   for each reason — judged not correct, an outdated value, an invented claim, no decline on a
   never-said question (an answer counts under every reason it fails; rows overlap).
2. Z4 — the memory systems on LSREP (Z4_LSREP_MEMORY_SYSTEMS §2, §6): Mem0, A-Mem and Graphiti beside
   ICE, plain search and long context, question by question on the same asks, pooled per suite; the
   synthetic suite with and without S9. Comparisons (FINAL §4's standing), no new primary test.
3. The smallest detectable difference per suite from the real paired counts (pre-registration §3).

    uv run --no-sync python experiments/final/results_extra.py
writes logs/final-run-main/final-results-extra.{json,md}
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import scoring as S  # noqa: E402

FINAL = ROOT / "logs/final-run-main"
Z4 = ROOT / "logs/z4-run-main"
SYSTEMS = ("mem0", "amem", "graphiti")
CONDITIONS = ("full_default", "bare_vector", "long_context", "recent_only") + SYSTEMS
SUITES = {
    "synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
    "synthetic without S9": ("S1", "S2", "S3", "S4", "S5", "S6", "S7"),
    "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B"),
}


def per_question(path):
    p = Path(path) / "report.json"
    return (json.loads(p.read_text()).get("scoring") or {}).get("per_question") or {} if p.exists() else {}


def suite_outcomes(histories):
    """{(condition, "h|ask"): outcome}, {"h|ask": facts}, and join counts per Z4 system."""
    outcomes, facts, joined = {}, {}, {s: 0 for s in SYSTEMS}
    for h in histories:
        final = per_question(FINAL / f"grade-{h}")
        for ask, q in final.items():
            key = f"{h}|{ask}"
            facts[key] = q
            for c in CONDITIONS:
                if c in q["outcomes"]:
                    outcomes[(c, key)] = q["outcomes"][c]
        for s in SYSTEMS:
            for ask, q in per_question(Z4 / f"grade-z4-{s}-{h}").items():
                key = f"{h}|{ask}"
                if key in facts and s in q["outcomes"]:
                    outcomes[(s, key)] = q["outcomes"][s]
                    joined[s] += 1
    return outcomes, facts, joined


def sca_parts(rows):
    done = [r for r in rows if r is not None]
    n = len(done)
    share = lambda xs: round(sum(xs) / n, 4) if n else None
    never = [r for r in done if r["never_said"]]
    return dict(graded=n, sca=share([r["m2"] for r in done]),
                fail_not_correct=share([not r["m1"] for r in done]),
                fail_outdated=share([bool(r["outdated"]) for r in done]),
                fail_invented=share([bool(r["invented"]) for r in done]),
                fail_no_decline_never_said=(round(sum(bool(r["confident_never_said"]) for r in never) / n, 4)
                                            if n else None),
                never_said_questions=len(never))


def suite(histories):
    outcomes, facts, joined = suite_outcomes(histories)
    asks = sorted(facts)
    out = dict(histories=list(histories), questions=len(asks), z4_rows_joined=joined, conditions={})
    for c in CONDITIONS:
        chosen = [a for a in asks if (c, a) in outcomes]
        if not chosen:
            continue
        rows = [outcomes[(c, a)] for a in chosen]
        tokens = [(outcomes[(c, a)] or {}).get("prompt_tokens") for a in chosen]
        out["conditions"][c] = dict(summary=S.summary(rows, tokens), sca_parts=sca_parts(rows),
                                    by_window={side: S.summary([outcomes[(c, a)] for a in chosen
                                                                if facts[a]["window"] == side])
                                               for side in ("in", "out")})
    comps = {}
    for s in SYSTEMS + ("bare_vector", "long_context"):
        for m in ("m1", "m2"):
            if any((s, a) in outcomes for a in asks):
                comps[f"full_default vs {s} · {m}"] = S.compare(S.paired(outcomes, "full_default", s, m, asks))
    for s in SYSTEMS:
        for m in ("m1", "m2"):
            comps[f"{s} vs bare_vector · {m}"] = S.compare(S.paired(outcomes, s, "bare_vector", m, asks))
    out["paired"] = comps
    n_pairs = len(S.paired(outcomes, "full_default", "bare_vector", "m2", asks))
    out["detectable_points"] = dict(pairs=n_pairs, all=round(S.detectable(n_pairs) * 100, 1) if n_pairs else None)
    return out


def pct(x):
    return "—" if x is None else f"{x * 100:.1f}%"


def markdown(res):
    lines = ["# FINAL — additions to final-report.md (SCA parts, Z4 memory systems, detectable difference)", ""]
    for name, r in res.items():
        lines += [f"## {name}", "", f"questions {r['questions']} · Z4 rows joined {r['z4_rows_joined']} · "
                  f"smallest detectable difference ~{r['detectable_points']['all']} points "
                  f"({r['detectable_points']['pairs']} pairs)", "",
                  "| condition | graded | ACC (M1) | SCA (M2) | not correct | outdated | invented | no decline (never said) "
                  "| uncertain | prompt tokens | tokens/correct |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for c, v in r["conditions"].items():
            s, p = v["summary"], v["sca_parts"]
            lines.append(f"| {c} | {s['graded']} | {pct(s['m1'])} | {pct(s['m2'])} | {pct(p['fail_not_correct'])} | "
                         f"{pct(p['fail_outdated'])} | {pct(p['fail_invented'])} | {pct(p['fail_no_decline_never_said'])} | "
                         f"{pct(s['uncertain'])} | {s.get('prompt_tokens')} | {s.get('tokens_per_correct')} |")
        lines += ["", "| paired comparison | pairs | difference (x − y) | 95% interval | McNemar p |", "|---|---|---|---|---|"]
        for k, t in r["paired"].items():
            if t.get("pairs"):
                ci = t.get("ci95")
                lines.append(f"| {k} | {t['pairs']} | {pct(t.get('diff'))} | "
                             f"{'—' if not ci else f'{ci[0] * 100:+.1f} … {ci[1] * 100:+.1f}'} | {t.get('p')} |")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    res = {name: suite(hs) for name, hs in SUITES.items()}
    (FINAL / "final-results-extra.json").write_text(json.dumps(res, indent=1) + "\n")
    (FINAL / "final-results-extra.md").write_text(markdown(res))
    print(FINAL / "final-results-extra.md")


if __name__ == "__main__":
    main()
