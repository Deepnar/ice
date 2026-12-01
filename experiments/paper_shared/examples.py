"""Worked examples for papers 2 and 3 — SYNTHETIC histories only (released data; never private text), each
picked by a fixed rule so the choice is reproducible, not hand-picked to flatter (2026-12-01).

  update         an `update` question ICE answers with the current value while long context gives a
                 superseded one (shortest such question, to quote whole)
  beyond_window  a question whose evidence lies beyond long context's 256K window: ICE correct, long
                 context not (S4 holds the synthetic out-of-window questions)
  system_outdated a question Mem0 / A-Mem / Graphiti answers with a superseded value while ICE is current
  claim_fp       a claim the claim check called invented that the maintainer's blind check found stated
                 (human sample, synthetic items; one carrying a checkable detail, 40-150 characters)
  advice         a never-said question that is an advice request (ALL_RESULTS D4), ICE's answer
  stale_ref      the reference made stale by the conversation itself (human sample item-053)

Each example keeps the question, the answer key (REQUIRED / SUPERSEDED), and each answer's opening; the
full answers stay in logs/. Writes experiments/paper_shared/generated/examples.{json,md} — the .md is for
the maintainer to read before an example goes into a paper.

    uv run --no-sync python experiments/paper_shared/examples.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
OUT = ROOT / "experiments/paper_shared/generated"
SYN = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")
SYSTEMS = ("mem0", "amem", "graphiti")
CLIP = 600


def answers(folder):
    if not (folder / "index.json").exists():
        return {}
    index = json.loads((folder / "index.json").read_text())["index"]
    rows = {}
    for line in (folder / "answers.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["prompt_sha256"]] = r
    return {k: (rows.get(sha) or {}).get("text", "") for k, sha in index.items()}


def occ(h):
    return {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
            for o in json.loads((ROOT / f"experiments/synth/plans/{h}.final-occurrences.json").read_text())}


def clip(t):
    t = (t or "").strip()
    return t if len(t) <= CLIP else t[:CLIP].rsplit(" ", 1)[0] + " …"


def entry(h, ask, o, texts, why):
    ref = o.get("reference") or {}
    return dict(history=h, ask=ask, why=why, question=o.get("question"), required=ref.get("required", []),
                superseded=ref.get("superseded", []), answers={c: clip(t) for c, t in texts.items()})


def main():
    picks = {"update": [], "beyond_window": [], "system_outdated": []}
    for h in SYN:
        pq = json.loads((FINAL / f"grade-{h}" / "report.json").read_text())["scoring"]["per_question"]
        ans = answers(FINAL / f"cloud-answers-{h}")
        sys_ans = {s: answers(Z4 / f"cloud-answers-z4-{s}-{h}") for s in SYSTEMS}
        sys_pq = {s: json.loads((Z4 / f"grade-z4-{s}-{h}" / "report.json").read_text())["scoring"]["per_question"]
                  for s in SYSTEMS if (Z4 / f"grade-z4-{s}-{h}" / "report.json").exists()}
        oc = occ(h)
        for ask, q in pq.items():
            ice, lc = q["outcomes"].get("full_default") or {}, q["outcomes"].get("long_context") or {}
            if ask not in oc:
                continue
            qlen = len(oc[ask].get("question") or "")
            if q.get("updated") and ice.get("m2") and lc.get("outdated"):
                picks["update"].append((qlen, h, ask, {c: ans.get(f"{c}|{ask}") for c in ("full_default", "long_context")}))
            if q.get("window") == "out" and ice.get("m1") and lc.get("m1") is False:
                picks["beyond_window"].append((qlen, h, ask, {c: ans.get(f"{c}|{ask}") for c in ("full_default", "long_context")}))
            for s, spq in sys_pq.items():
                so = ((spq.get(ask) or {}).get("outcomes") or {}).get(s) or {}
                if so.get("outdated") and ice.get("m2"):
                    picks["system_outdated"].append((qlen, h, ask, {"full_default": ans.get(f"full_default|{ask}"),
                                                                    s: sys_ans[s].get(f"{s}|{ask}")}))
    res = {}
    why = {"update": "update question: ICE current, long context gives a superseded value",
           "beyond_window": "evidence beyond long context's 256K window: ICE correct, long context not",
           "system_outdated": "a memory system gives a superseded value; ICE is current"}
    for kind, xs in picks.items():
        xs.sort(key=lambda x: (x[0], x[1], x[2]))
        res[kind] = dict(candidates=len(xs), examples=[entry(h, ask, occ(h)[ask], texts, why[kind])
                                                      for _, h, ask, texts in xs[:3]])
    # from the blind human sample (synthetic items only)
    hs = FINAL / "human-sample"
    key, verdicts = json.loads((hs / "key.json").read_text()), json.loads((hs / "verdicts.json").read_text())
    import re
    page = json.loads(re.search(r"const ITEMS=(.*?);\nconst KEY=", (hs / "grade.html").read_text(), re.S).group(1)
                      .replace("<\\/", "</"))
    items = {i["id"]: i for i in page}
    fp = []
    for i, k in key.items():
        if k["history"] not in SYN:
            continue
        for n, v in enumerate(k["claim_verdicts"]):
            if v == "confirmed_invented" and ((verdicts.get(i) or {}).get("claims") or {}).get(str(n)) == "stated":
                fp.append(dict(item=i, history=k["history"], question=items[i]["question"],
                               claim=items[i]["claims"][n]["text"], condition=k["condition"]))
    from experiments.final.sca_recheck import details
    quotable = [x for x in fp if details(x["claim"]) and 40 <= len(x["claim"]) <= 150]   # carries a checkable detail
    res["claim_fp"] = dict(candidates=len(fp), examples=sorted(quotable, key=lambda x: (-len(details(x["claim"])), x["item"]))[:3])
    for kind, item, why_ in (("stale_ref", "item-053", "the conversation changed the value; the answer key did not"),
                             ("advice", "item-020", "a never-said question that is an advice request")):
        it = items[item]
        res[kind] = dict(examples=[dict(item=item, history=key[item]["history"], why=why_, question=it["question"],
                                        required=it["required"], answer=clip(it["answer"]),
                                        maintainer=(verdicts.get(item) or {}).get("grade"),
                                        judge=key[item]["judge_grade"])])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "examples.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    md = ["# Worked examples (synthetic only) — generated by examples.py; read before quoting", ""]
    for kind, x in res.items():
        md += [f"## {kind}" + (f" ({x['candidates']} candidates)" if "candidates" in x else ""), ""]
        for e in x["examples"]:
            md += [f"**{e.get('history')} · {e.get('ask', e.get('item'))}** — {e.get('why', '')}", "",
                   f"> Q: {e.get('question')}", ""]
            if e.get("required"):
                md += [f"REQUIRED: {e['required']} · SUPERSEDED: {e.get('superseded', [])}", ""]
            if e.get("claim"):
                md += [f"Flagged claim (maintainer: stated): {e['claim']}", ""]
            for c, t in (e.get("answers") or {}).items():
                md += [f"*{c}:* {t}", ""]
            if e.get("answer"):
                md += [f"*answer ({e.get('maintainer')} / judge {e.get('judge')}):* {e['answer']}", ""]
    (OUT / "examples.md").write_text("\n".join(md) + "\n")
    print(json.dumps({k: v.get("candidates", len(v["examples"])) for k, v in res.items()}))


if __name__ == "__main__":
    main()
