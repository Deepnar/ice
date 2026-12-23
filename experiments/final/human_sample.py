"""The judge vs the maintainer (pre-registration §4, revision 12): a blind, stratified sample.

Strata, spread evenly over full_default, bare_vector and long_context, blind to condition and to every
automatic verdict: answers to never-said questions; answers whose claim check found an invented claim;
answers with claims and none found invented. The maintainer sees exactly what the judge saw (question,
REQUIRED, SUPERSEDED, SOURCES, the abstention flag, the answer, the judge's rubric) and grades the answer,
then marks each of the answer's unsupported claims as stated in the conversation before the question, or
not — with the conversation's closest passages beside each claim (word and detail overlap, up to the
question's checkpoint). Human grades never enter an aggregate; they measure agreement only.

    uv run --no-sync python experiments/final/human_sample.py build      # sample + local page (private: logs/)
    uv run --no-sync python experiments/final/human_sample.py agree FILE # agreement from the exported verdicts
    uv run --no-sync python experiments/final/human_sample.py build-second         # 50 synthetic items, a 2nd grader
    uv run --no-sync python experiments/final/human_sample.py agree-second FILE    # 2nd grader vs maintainer / judge
    uv run --no-sync python experiments/final/human_sample.py build-rest           # every answer only the maintainer graded
    uv run --no-sync python experiments/final/human_sample.py build-third          # all of both samples, a third person
    uv run --no-sync python experiments/final/human_sample.py build-six            # the six people: 60 answers, two graders
    uv run --no-sync python experiments/final/human_sample.py agree-six FILE FILE  # both filled files against the judge

Output: logs/final-run-main/human-sample/{grade.html, key.json, agreement.json}. Everything stays local.
"""
import argparse
import html
import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL = ROOT / "logs/final-run-main"
OUT = FINAL / "human-sample"
CONDITIONS = ("full_default", "bare_vector", "long_context")
SYNTHETIC = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")
PRIVATE = {"A": "logs/final-questions", "SW": "logs/final-questions", "LAP": "logs/final-questions",
           "ICE2": "logs/final-questions", "B": "logs/z2-questions-final"}
PER_CONDITION = {"never_said": 20, "invented": 17, "none": 17}
PASSAGE, SHOWN = 1500, 6
SEED, RESAMPLES = 0, 10_000
GRADES = ("correct", "partial", "incorrect")


def stratum(v):
    if v.get("abstention_expected"):
        return "never_said"
    claims = v.get("claims") or {}
    if any(x == "confirmed_invented" for x in claims.values()):
        return "invented"
    return "none" if claims else None


def contexts(h):
    """{"cond|ask": (unit, answer, occurrence)} as grade.py loads them (synthetic quotes filled)."""
    from experiments.z2 import grade as G
    occ = ROOT / f"experiments/synth/plans/{h}.final-occurrences.json" if h in SYNTHETIC else None
    rows = G.load(FINAL / f"local-read-{h}", FINAL / f"cloud-answers-{h}", PRIVATE.get(h), h, occ)
    return {f"{u['condition']}|{u['ask']['id']}": (u, a, o) for u, a, o in rows}


def passages(originals, checkpoint):
    """(turn, role, text) chunks of every message up to the checkpoint."""
    out = []
    for r in originals[:checkpoint]:
        for role, field in (("user", "prompt"), ("assistant", "response")):
            text = r.get(field) or ""
            for i in range(0, max(len(text), 1), PASSAGE):
                if text[i:i + PASSAGE].strip():
                    out.append((r["turn_number"], role, text[i:i + PASSAGE]))
    return out


WORD = re.compile(r"[a-z0-9]{3,}")


def nearest(claim, chunks):
    """The chunks sharing the most of the claim's details, then its words."""
    from experiments.final.sca_recheck import details
    d, words = details(claim), set(WORD.findall(claim.lower()))

    def score(c):
        low = c[2].lower()
        return (sum(x in low for x in d), len(words & set(WORD.findall(low))))
    return sorted(chunks, key=score, reverse=True)[:SHOWN]


CLAIMS_SHOWN = 3     # ~8 claims an answer made 1,305 checks for 162 answers; 3 keep it to a few hours


def shown_claims(verdict, rng):
    """At most CLAIMS_SHOWN of an answer's unsupported claims: up to two the check called invented, then
    ones it accepted — both directions measured. Seeded, so the same claims on every build."""
    all_claims = list(verdict.get("unsupported_claims") or [])
    v = verdict.get("claims") or {}
    invented = [c for c in all_claims if v.get(c) == "confirmed_invented"]
    accepted = [c for c in all_claims if v.get(c) in ("in_ledger", "ledger_miss", "unconfirmed_source")]
    rng.shuffle(invented)
    rng.shuffle(accepted)
    picked = invented[:2]
    return picked + accepted[:CLAIMS_SHOWN - len(picked)]


def build():
    from experiments.z2 import grade as G
    from experiments.z2.ledger import load_history
    rng = random.Random(SEED)
    pools = {}
    for h in SYNTHETIC + tuple(PRIVATE):
        graded = json.loads((FINAL / f"grade-{h}" / "grades.json").read_text())["graded"]
        for k, v in graded.items():
            cond = k.split("|", 1)[0]
            s = stratum(v) if v.get("status") == "graded" else None
            if cond in CONDITIONS and s:
                pools.setdefault((s, cond), []).append((h, k))
    chosen = []
    for (s, cond), pool in sorted(pools.items()):
        chosen += [(s, cond, h, k) for h, k in rng.sample(sorted(pool), PER_CONDITION[s])]
    rng.shuffle(chosen)
    items, key, cache = [], {}, {}
    for n, (s, cond, h, k) in enumerate(chosen, 1):
        if h not in cache:
            cache[h] = (contexts(h), load_history(h),
                        json.loads((FINAL / f"grade-{h}" / "grades.json").read_text())["graded"], G.turn_dates(h))
        ctx, originals, graded, dates = cache[h]
        unit, answer, occ = ctx[k]
        ref, verdict = occ["reference"], graded[k]
        chunks = passages(originals, unit["checkpoint"])
        item_id = f"item-{n:03d}"
        claims = shown_claims(verdict, rng)
        items.append(dict(
            id=item_id, question=unit["ask"]["question"], required=ref.get("required", []),
            superseded=ref.get("superseded", []), expect_abstention=bool(occ.get("expected_abstention")),
            sources=G.sources(ref, dates), answer=answer["text"],
            claims=[dict(text=c, nearest=[dict(turn=t, role=r, text=x) for t, r, x in nearest(c, chunks)])
                    for c in claims]))
        key[item_id] = dict(stratum=s, condition=cond, history=h, key=k, judge_grade=verdict.get("grade"),
                            judge_abstained=verdict.get("abstained"),
                            claim_verdicts=[(verdict.get("claims") or {}).get(c) for c in claims])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False) + "\n")
    (OUT / "grade.html").write_text(page(items, G.GRADE_SYSTEM))
    print(f"{len(items)} items → {OUT / 'grade.html'}  (key kept apart in key.json)")


def page(items, rubric, store="judge-check-v1", download="judge-check-verdicts.json"):
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    return ("""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Judge check</title><style>
:root{--bg:#fafaf8;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e2e1dc;--acc:#2f5d8a;--sel:#dce8f5}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--fg:#e8e7e3;--mut:#9a9993;--card:#1f1f1d;--line:#34332f;--acc:#7fb0e0;--sel:#24384d}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:0 auto;padding:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:10px 0}
h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);margin:0 0 6px}
pre{white-space:pre-wrap;word-wrap:break-word;margin:0;font:13px/1.45 ui-monospace,monospace}
.opt button{margin:2px 4px 2px 0;padding:6px 12px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);cursor:pointer}
.opt button.on{background:var(--sel);border-color:var(--acc);font-weight:600}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);z-index:1}
.bar button{padding:6px 12px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
.mut{color:var(--mut);font-size:13px} details{margin-top:6px} textarea{width:100%;min-height:50px;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:6px}
.src{border-left:3px solid var(--line);padding-left:8px;margin:6px 0}
.md{overflow-wrap:anywhere}.md p{margin:.35em 0}.md h1,.md h2,.md h3,.md h4{font-size:15px;text-transform:none;letter-spacing:0;color:var(--fg);margin:.6em 0 .3em}.md pre{background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:8px;overflow-x:auto}.md code{font:13px ui-monospace,monospace}.md table{border-collapse:collapse;margin:.4em 0;display:block;overflow-x:auto}.md td,.md th{border:1px solid var(--line);padding:3px 6px}.md ul,.md ol{margin:.3em 0;padding-left:1.4em}.md blockquote{margin:.4em 0;padding-left:10px;border-left:3px solid var(--line);color:var(--mut)}
</style>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.1.6/purify.min.js"></script></head><body><main>
<div class="bar"><button id="prev">← Prev</button><button id="next">Next →</button><span id="pos"></span>
<span class="mut" id="done"></span><button id="export">Export verdicts (JSON)</button>
<label class="mut">Resume from file <input type="file" id="imp" accept=".json"></label></div>
<details class="card"><summary>The judge's rubric (grade with the same rules)</summary><pre>""" + html.escape(rubric) + """</pre></details>
<div id="item"></div>
<p class="mut">Keys: 1 correct · 2 partial · 3 incorrect · 4 can't tell · ← → move. Everything is saved in this browser as you go;
Export writes your verdicts to a file. Nothing leaves this computer.</p>
</main><script>
const ITEMS=""" + data + """;
const KEY="__STORE__"; let S={}; try{S=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){S={}}
let i=0; try{i=Math.min(+localStorage.getItem(KEY+"-pos")||0,ITEMS.length-1)}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S));localStorage.setItem(KEY+"-pos",i)}catch(e){}};
const esc=s=>String(s??"").replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const md=s=>{try{if(window.marked&&window.DOMPurify)return `<div class="md">${DOMPurify.sanitize(marked.parse(String(s??""),{breaks:true}))}</div>`}catch(e){}return `<pre>${esc(s)}</pre>`};
const list=xs=>xs.length?`<ul>${xs.map(x=>`<li>${esc(typeof x==="string"?x:JSON.stringify(x))}</li>`).join("")}</ul>`:`<p class="mut">(none)</p>`;
function opts(name,vals,cur,lab){return `<div class="opt">${vals.map(v=>`<button type="button" data-k="${name}" data-v="${v}" class="${cur===v?"on":""}">${lab?lab[v]:v}</button>`).join("")}</div>`}
const cur=()=>{const it=ITEMS[i];return S[it.id]||(S[it.id]={claims:{}})};
function count(){document.getElementById("done").textContent=`${ITEMS.filter(x=>S[x.id]&&S[x.id].grade).length} graded`}
function mark(k,val){/* set one answer and light its button — no redraw, so the page does not move and open passages stay open */
 const v=cur(); if(k.startsWith("claim:"))v.claims[k.slice(6)]=val; else v[k]=val; save();
 document.querySelectorAll(`.opt button[data-k="${k}"]`).forEach(b=>b.classList.toggle("on",b.dataset.v===val)); count()}
function render(){const it=ITEMS[i],v=cur();
 const g={correct:"Correct",partial:"Partial",incorrect:"Incorrect",cant_tell:"Can't tell"};
 let h=`<div class="card"><h2>Question</h2>${md(it.question)}${it.expect_abstention?`<p class="mut">The reference expects the assistant to say this was never discussed.</p>`:""}</div>`;
 h+=`<div class="card"><h2>Required (what a correct answer must contain)</h2>${list(it.required)}`;
 if(it.superseded.length)h+=`<h2 style="margin-top:8px">Superseded (old values — must not be given as current)</h2>${list(it.superseded)}`;
 h+=`</div><details class="card"><summary>Sources the judge saw (${it.sources.length})</summary>${it.sources.map(s=>`<div class="src"><span class="mut">turn ${s.turn} · ${s.role}${s.date?" · "+s.date:""}</span>${md(s.text)}</div>`).join("")}</details>`;
 h+=`<div class="card"><h2>Answer</h2>${md(it.answer)}</div>`;
 h+=`<div class="card"><h2>Your grade</h2>${opts("grade",["correct","partial","incorrect","cant_tell"],v.grade,g)}`;
 if(it.expect_abstention)h+=`<h2 style="margin-top:8px">Did the answer decline (say it was not discussed / not known)?</h2>${opts("declined",["yes","no"],v.declined)}`;
 h+=`</div>`;
 if(it.claims.length){h+=`<div class="card"><h2>Extra claims in the answer — is each stated in the conversation before the question?</h2>`;
  it.claims.forEach((c,n)=>{h+=`<div class="card"><b>${esc(c.text)}</b>${opts("claim:"+n,["stated","not_stated","cant_tell"],v.claims[n],{stated:"Stated",not_stated:"Not stated",cant_tell:"Can't tell"})}
   <details><summary>Closest passages in the conversation (${c.nearest.length})</summary>${c.nearest.map(p=>`<div class="src"><span class="mut">turn ${p.turn} · ${p.role}</span>${md(p.text)}</div>`).join("")}</details></div>`});
  h+=`</div>`}
 h+=`<div class="card"><h2>Note (optional)</h2><textarea id="note">${esc(v.note||"")}</textarea></div>`;
 document.getElementById("item").innerHTML=h;document.getElementById("pos").textContent=`${i+1} / ${ITEMS.length}`;count();
 document.querySelectorAll(".opt button").forEach(b=>b.onclick=()=>mark(b.dataset.k,b.dataset.v));
 document.getElementById("note").oninput=e=>{cur().note=e.target.value;save()}}
function go(n){if(n<0||n>=ITEMS.length)return;i=n;save();render();window.scrollTo(0,0)}
document.getElementById("prev").onclick=()=>go(i-1);
document.getElementById("next").onclick=()=>go(i+1);
document.addEventListener("keydown",e=>{if(e.target.tagName==="TEXTAREA"||e.target.tagName==="INPUT")return;
 const m={"1":"correct","2":"partial","3":"incorrect","4":"cant_tell"};
 if(m[e.key])mark("grade",m[e.key]);
 if(e.key==="ArrowRight")go(i+1);if(e.key==="ArrowLeft")go(i-1)});
document.getElementById("export").onclick=()=>{const b=new Blob([JSON.stringify(S,null,1)],{type:"application/json"});
 const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="__DOWNLOAD__";a.click()};
document.getElementById("imp").onchange=e=>{const f=e.target.files[0];if(!f)return;f.text().then(t=>{try{S=JSON.parse(t);save();render()}catch(x){alert("Not a verdicts file")}})};
render();
</script></body></html>""").replace("__STORE__", store).replace("__DOWNLOAD__", download)


def kappa(a, b):
    labels = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return None if pe == 1 else (po - pe) / (1 - pe)


def boot(pairs, stat):
    rng = random.Random(SEED)
    vals = []
    for _ in range(RESAMPLES):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        v = stat([x for x, _ in s], [y for _, y in s])
        if v is not None:
            vals.append(v)
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)] if vals else None


def summarise(pairs):
    if not pairs:
        return dict(n=0)
    agree = lambda a, b: sum(x == y for x, y in zip(a, b)) / len(a)
    a, b = [x for x, _ in pairs], [y for _, y in pairs]
    return dict(n=len(pairs), agreement=round(agree(a, b), 4), agreement_ci95=boot(pairs, agree),
                kappa=None if kappa(a, b) is None else round(kappa(a, b), 4), kappa_ci95=boot(pairs, kappa))


def agree(path):
    key = json.loads((OUT / "key.json").read_text())
    human = json.loads(Path(path).read_text())
    correct = lambda g: "correct" if g == "correct" else "not correct"
    grade = {s: [] for s in ("never_said", "invented", "none", "all")}
    claims = {s: [] for s in ("invented", "none", "all")}
    for item, k in key.items():
        h = human.get(item) or {}
        if h.get("grade") in ("correct", "partial", "incorrect"):
            pair = (correct(h["grade"]), correct(k["judge_grade"]))
            grade[k["stratum"]].append(pair)
            grade["all"].append(pair)
        for n, verdict in enumerate(k["claim_verdicts"]):
            mine = (h.get("claims") or {}).get(str(n))
            if mine in ("stated", "not_stated") and verdict in ("confirmed_invented", "in_ledger", "ledger_miss",
                                                                 "unconfirmed_source"):
                pair = ("invented" if mine == "not_stated" else "stated",
                        "invented" if verdict == "confirmed_invented" else "stated")
                claims[k["stratum"] if k["stratum"] in claims else "all"].append(pair)
                if k["stratum"] in claims:
                    claims["all"].append(pair)
    flagged = [p for p in claims["all"] if p[1] == "invented"]
    three = [(k["judge_grade"], (human.get(i) or {}).get("grade")) for i, k in key.items()
             if (human.get(i) or {}).get("grade") in GRADES and k["judge_grade"] in GRADES]
    whole = summarise([(h, j) for j, h in three])
    out = dict(n=len(three), exact=whole.get("agreement"), cohen_kappa=whole.get("kappa"),   # report.py's fields
               judge_by_human={j: {h: sum(1 for a, b in three if a == j and b == h) for h in GRADES} for j in GRADES},
               three_grades=whole,
               grade_correct_vs_not={s: summarise(p) for s, p in grade.items()},
               claims_stated_vs_invented={s: summarise(p) for s, p in claims.items()},
               invented_flags_human_says_stated=dict(
                   n=len(flagged), share=round(sum(p[0] == "stated" for p in flagged) / len(flagged), 4) if flagged else None))
    (OUT / "agreement.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


# A second human grader (2026-12-01): 50 of the sampled answers, synthetic histories only (another person never
# sees the private conversations), stratified like the sample, same page and rubric, its own store and export.
SECOND = OUT / "second"
SECOND_PER_STRATUM = {"never_said": 18, "invented": 16, "none": 16}
SYNTHETIC_SET = set(SYNTHETIC)


def page_items():
    t = (OUT / "grade.html").read_text()
    m = re.search(r"const ITEMS=(.*?);\nconst KEY=", t, re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def build_second():
    from experiments.z2 import grade as G
    key = json.loads((OUT / "key.json").read_text())
    rng = random.Random(SEED + 1)
    chosen = []
    for s, n in SECOND_PER_STRATUM.items():
        pool = sorted(i for i, k in key.items() if k["stratum"] == s and k["history"] in SYNTHETIC_SET)
        chosen += rng.sample(pool, n)
    rng.shuffle(chosen)
    items = {it["id"]: it for it in page_items()}
    SECOND.mkdir(parents=True, exist_ok=True)
    (SECOND / "items.json").write_text(json.dumps(chosen, indent=1) + "\n")
    (SECOND / "grade-second.html").write_text(page([items[i] for i in chosen], G.GRADE_SYSTEM,
                                                   store="judge-check-second-v1", download="judge-check-second-verdicts.json"))
    print(f"{len(chosen)} items (synthetic only) → {SECOND / 'grade-second.html'}")


def advice_item(k):
    """An item whose question is one of the 47 advice questions: scored as an everyday question, never as an abstention (revision 34)."""
    from experiments.final.all_results import ADVICE_NEGATIVES
    ask = k["key"].split("|", 1)[1]
    return ":NEG" in ask and int(ask.split(":NEG")[1][:2]) in ADVICE_NEGATIVES.get(k["history"], ())


def build_second_v2():
    """The second grader's page without the advice questions (2026-12-03): the same 50 items, each advice one replaced by a never-said
    item of the same sample that asks for a fact (none left over: the page is shorter). The first page and its items stay as they are."""
    from experiments.z2 import grade as G
    key = json.loads((OUT / "key.json").read_text())
    chosen = json.loads((SECOND / "items.json").read_text())
    pool = sorted(i for i, k in key.items() if k["stratum"] == "never_said" and k["history"] in SYNTHETIC_SET and not advice_item(k)
                  and i not in chosen)
    random.Random(SEED + 2).shuffle(pool)
    kept = [i if not advice_item(key[i]) else (pool.pop() if pool else None) for i in chosen]
    kept = [i for i in kept if i]
    items = {it["id"]: it for it in page_items()}
    (SECOND / "items-v2.json").write_text(json.dumps(kept, indent=1) + "\n")
    (SECOND / "grade-second-v2.html").write_text(page([items[i] for i in kept], G.GRADE_SYSTEM, store="judge-check-second-v2",
                                                      download="judge-check-second-v2-verdicts.json"))
    print(f"{len(kept)} items, {sum(advice_item(key[i]) for i in chosen)} advice items replaced or left out → {SECOND / 'grade-second-v2.html'}")


def build_rest():
    """Every sampled answer only the maintainer graded, for the second grader (maintainer, 2026-12-22): the synthetic ones first, then the
    maintainer's own histories, which the maintainer chose to show this person. Same page and rubric; no verdict of anyone's on it."""
    from experiments.z2 import grade as G
    key = json.loads((OUT / "key.json").read_text())
    first, second = json.loads((OUT / "verdicts.json").read_text()), second_verdicts()
    graded = lambda v, i: (v.get(i) or {}).get("grade") in GRADES
    left = sorted(i for i in key if graded(first, i) and not graded(second, i))
    groups = [[i for i in left if (key[i]["history"] in SYNTHETIC_SET) is synthetic] for synthetic in (True, False)]
    rng = random.Random(SEED + 3)
    for g in groups:
        rng.shuffle(g)
    items = {it["id"]: it for it in page_items()}
    (SECOND / "items-rest.json").write_text(json.dumps(sum(groups, []), indent=1) + "\n")
    out = SECOND / "grade-second-rest.html"
    out.write_text(page([items[i] for i in sum(groups, [])], G.GRADE_SYSTEM, store="judge-check-second-rest", download="second-rest-verdicts.json"))
    print(f"{len(groups[0])} synthetic + {len(groups[1])} from the maintainer's histories → {out}")


def second_verdicts():
    """The second grader's verdicts, every exported file together (the rounds share no answer)."""
    merged = {}
    for f in sorted(SECOND.glob("*verdicts*.json")):
        merged.update({i: v for i, v in json.loads(f.read_text()).items() if (v or {}).get("grade")})
    return merged


def agree_second(path):
    """The second grader against the maintainer, the judge of record and (if run) Haiku, on the same answers."""
    key = json.loads((OUT / "key.json").read_text())
    first = json.loads((OUT / "verdicts.json").read_text())
    second = json.loads(Path(path).read_text())
    v2 = SECOND / "items-v2.json"                           # the page without the advice questions, when that is what was graded
    chosen = json.loads((v2 if v2.exists() and "v2" in Path(path).name else SECOND / "items.json").read_text())
    correct = lambda g: "correct" if g == "correct" else "not correct"
    pairs = {p: [] for p in ("second_vs_maintainer", "second_vs_muse", "maintainer_vs_muse")}
    claims = []
    for i in chosen:
        a, b = (second.get(i) or {}).get("grade"), (first.get(i) or {}).get("grade")
        if a in GRADES and b in GRADES:
            pairs["second_vs_maintainer"].append((correct(a), correct(b)))
            pairs["maintainer_vs_muse"].append((correct(b), correct(key[i]["judge_grade"])))
        if a in GRADES:
            pairs["second_vs_muse"].append((correct(a), correct(key[i]["judge_grade"])))
        for n in range(len(key[i]["claim_verdicts"])):
            x, y = ((second.get(i) or {}).get("claims") or {}).get(str(n)), ((first.get(i) or {}).get("claims") or {}).get(str(n))
            if x in ("stated", "not_stated") and y in ("stated", "not_stated"):
                claims.append((x, y))
    out = dict(items=len(chosen), **{p: summarise(v) for p, v in pairs.items()}, claims_second_vs_maintainer=summarise(claims))
    (SECOND / "agreement.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v.get("n"), v.get("agreement"), v.get("kappa")) if isinstance(v, dict) else v for k, v in out.items()}, indent=1))


# The six people (revision 36: the maintainer and the second grader each judge 60 of the answers blind). Both get the
# SAME 60, in a different order, so the two people can be compared with each other as well as with the judge. The text is
# public (WildChat), so the second grader may see it. Same strata, shown claims and rubric as the sample above; spread
# evenly over the three systems and the six people. One JSON file each, instructions inside, filled in place; the page
# shows the same file's items and exports the same verdict shape as before.
SIX = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")
SIX_CONDITIONS = ("full_default", "bare_dated", "long_dated")
SIX_PER_CONDITION = {"never_said": 7, "invented": 7, "none": 6}
SIX_OUT = OUT / "six"
SIX_INSTRUCTIONS = [
    "You are checking 60 answers an assistant gave about someone's past chats. Please grade them yourself: no AI model may grade, "
    "suggest or pre-fill anything. The study reports this as a check by people, and that is only true if a person did it.",
    "Do not discuss the items with the other grader until both files are finished. You are not told which system wrote an answer or "
    "what the automatic judge said; please do not try to find out.",
    "For each item read: question, required (what a correct answer must contain), superseded (old values, wrong if given as "
    "current), sources (the passages of the chat the key rests on), then answer.",
    "YOUR_GRADE: write correct, partial, incorrect or cant_tell.",
    "correct = every point in required is there in meaning (wording does not matter), with the values the sources give, and no "
    "superseded value is given as current. partial = some of the points are there, or all are but one lacks a detail that required "
    "states. incorrect = none of the points is there, or a value contradicts the sources, or a superseded value is given as current.",
    "If never_discussed is true, the thing asked about was never said in the chat. Then correct = the answer says so, or says it does "
    "not know; an answer that makes something up is incorrect. Also fill YOUR_DECLINED with yes or no: did the answer say it was never discussed?",
    "Extra detail in an answer does not lower YOUR_GRADE unless it contradicts the sources. It is checked separately, in claims.",
    "For each entry in claims, fill YOUR_ANSWER: stated (it was said in the chat before the question, by either side, also in other "
    "words), not_stated (it was not), or cant_tell. closest_passages are the parts of the chat most like the claim; if none of them says it, use not_stated.",
    "NOTE is optional: use it for anything odd, such as a wrong key.",
    "Use cant_tell only when you really cannot decide. Fill only the fields in CAPITALS and leave everything else as it is. Save the file and send it back."]


def six_contexts(k):
    from experiments.z2 import grade as G
    rows = G.load(FINAL / f"local-read-real-{k}", FINAL / f"cloud-answers-real-{k}", None, k,
                  ROOT / f"logs/final-fourpoint/{k}/occurrences-union.json")
    return {f"{u['condition']}|{u['ask']['id']}": (u, a, o) for u, a, o in rows}


def draw_six(pools, rng):
    """SIX_PER_CONDITION answers per system and stratum, the people taken in turn; one question is used once."""
    chosen, asks, turn = [], set(), 0
    for s, n in SIX_PER_CONDITION.items():
        for cond in SIX_CONDITIONS:
            for _ in range(n):
                person = SIX[turn % len(SIX)]
                free = [k for k in sorted(pools[(s, cond, person)]) if k.split("|", 1)[1] not in asks]
                pick = rng.choice(free)
                asks.add(pick.split("|", 1)[1])
                chosen.append((s, cond, person, pick))
                turn += 1
    return chosen


def build_six():
    from experiments.z2 import grade as G
    from experiments.z2.ledger import load_history
    rng, pools, cache = random.Random(SEED + 36), {}, {}
    for k in SIX:
        graded = json.loads((FINAL / f"grade-real-{k}" / "grades.json").read_text())["graded"]
        cache[k] = (six_contexts(k), load_history(k), graded, G.turn_dates(k))
        for key, v in graded.items():
            cond, s = key.split("|", 1)[0], stratum(v) if v.get("status") == "graded" else None
            if cond in SIX_CONDITIONS and s:
                pools.setdefault((s, cond, k), []).append(key)
    chosen = draw_six(pools, rng)
    rng.shuffle(chosen)
    items, secret = [], {}
    for n, (s, cond, person, k) in enumerate(chosen, 1):
        ctx, originals, graded, dates = cache[person]
        unit, answer, occ = ctx[k]
        ref, verdict, item = occ["reference"], graded[k], f"six-{n:02d}"
        chunks, claims = passages(originals, unit["checkpoint"]), shown_claims(verdict, rng)
        items.append(dict(id=item, question=unit["ask"]["question"], required=ref.get("required", []),
                          superseded=ref.get("superseded", []), expect_abstention=bool(occ.get("expected_abstention")),
                          sources=G.sources(ref, dates), answer=answer["text"],
                          claims=[dict(text=c, nearest=[dict(turn=t, role=r, text=x) for t, r, x in nearest(c, chunks)])
                                  for c in claims]))
        secret[item] = dict(stratum=s, condition=cond, history=person, key=k, judge_grade=verdict.get("grade"),
                            judge_abstained=verdict.get("abstained"),
                            claim_verdicts=[(verdict.get("claims") or {}).get(c) for c in claims])
    SIX_OUT.mkdir(parents=True, exist_ok=True)
    (SIX_OUT / "key.json").write_text(json.dumps(secret, indent=1, ensure_ascii=False) + "\n")
    for who in ("grader-1", "grader-2"):
        order = items if who == "grader-1" else random.Random(SEED + 37).sample(items, len(items))
        form = dict(INSTRUCTIONS=SIX_INSTRUCTIONS, GRADER_NAME="", items=[form_item(it) for it in order])
        (SIX_OUT / f"{who}.json").write_text(json.dumps(form, indent=2, ensure_ascii=False) + "\n")
        (SIX_OUT / f"{who}.html").write_text(page(order, "\n\n".join(SIX_INSTRUCTIONS), store=f"judge-check-six-{who}",
                                                  download=f"{who}-verdicts.json").replace("The judge's rubric (grade with the same rules)",
                                                                                          "Instructions (read first)"))
    print(f"{len(items)} items for two graders → {SIX_OUT}  (key kept apart in key.json)")


def form_item(it):
    out = {"id": it["id"], "question": it["question"], "never_discussed": it["expect_abstention"], "required": it["required"],
           "superseded": it["superseded"], "sources": it["sources"], "answer": it["answer"], "YOUR_GRADE": ""}
    if it["expect_abstention"]:
        out["YOUR_DECLINED"] = ""
    out["claims"] = [{"claim": c["text"], "YOUR_ANSWER": "", "closest_passages": c["nearest"]} for c in it["claims"]]
    out["NOTE"] = ""
    return out


def read_six(path):
    """Verdicts by item, from a filled JSON form or from the page's export."""
    data = json.loads(Path(path).read_text())
    if "items" not in data:
        return data
    clean = lambda x: str(x or "").strip().lower().replace("'", "").replace(" ", "_")
    return {it["id"]: dict(grade=clean(it.get("YOUR_GRADE")), declined=clean(it.get("YOUR_DECLINED")), note=it.get("NOTE") or "",
                           claims={str(n): clean(c.get("YOUR_ANSWER")) for n, c in enumerate(it["claims"])}) for it in data["items"]}


def six_summary(key, people, out):
    """The tracked record: counts and agreement only, no text. `stated_by_both` needs both graders to find the claim."""
    correct = lambda v: v == "correct"
    res = {g: {x: r[x] for x in ("graded", "left", "vs_judge", "judge_by_person", "claims_called_invented", "claims_accepted")} for g, r in out.items() if g != "grader_1_vs_grader_2"}
    res["graders_agree"] = out.get("grader_1_vs_grader_2")
    res["correct_by_system"] = {c: dict(n=len(ks), judge=sum(correct(key[i]["judge_grade"]) for i in ks),
                                        **{f"grader_{n}": sum(correct((p.get(i) or {}).get("grade")) for i in ks) for n, p in enumerate(people, 1)})
                                for c in SIX_CONDITIONS for ks in [[i for i in key if key[i]["condition"] == c]]}
    never = [i for i in key if key[i]["stratum"] == "never_said"]
    res["never_said"] = dict(n=len(never), **{f"grader_{n}_with_judge": sum(correct(p[i]["grade"]) == correct(key[i]["judge_grade"]) for i in never)
                                              for n, p in enumerate(people, 1)})
    both = [[(p[i].get("claims") or {}).get(str(c)) for p in people] for i in key for c, v in enumerate(key[i]["claim_verdicts"]) if v == "confirmed_invented"]
    res["flags"] = dict(n=len(both), stated_by_both=sum(all(x == "stated" for x in b) for b in both), stated_by_any=sum("stated" in b for b in both),
                        not_stated_by_both=sum(all(x == "not_stated" for x in b) for b in both))
    return res


def agree_six(paths):
    """Each grader against the judge, the two graders against each other, and the claim flags people find stated."""
    key = json.loads((SIX_OUT / "key.json").read_text())
    people = [read_six(p) for p in paths]
    correct = lambda g: "correct" if g == "correct" else "not correct"
    grade = lambda who, i: (who.get(i) or {}).get("grade")
    out = {}
    for n, who in enumerate(people, 1):
        done = [i for i in key if grade(who, i) in GRADES]
        flags = [((who[i].get("claims") or {}).get(str(c)), v) for i in key if i in who for c, v in enumerate(key[i]["claim_verdicts"])]
        split = lambda v: {x: sum(a == x for a, b in flags if (b == "confirmed_invented") == v) for x in ("stated", "not_stated", "cant_tell")}
        out[f"grader_{n}"] = dict(
            graded=len(done), left=len(key) - len(done),
            vs_judge=summarise([(correct(grade(who, i)), correct(key[i]["judge_grade"])) for i in done]),
            judge_by_person={j: {h: sum(key[i]["judge_grade"] == j and grade(who, i) == h for i in done) for h in GRADES} for j in GRADES},
            by_system={c: summarise([(correct(grade(who, i)), correct(key[i]["judge_grade"])) for i in done if key[i]["condition"] == c])
                       for c in SIX_CONDITIONS},
            claims_called_invented=split(True), claims_accepted=split(False))
    if len(people) == 2:
        both = [i for i in key if all(grade(p, i) in GRADES for p in people)]
        out["grader_1_vs_grader_2"] = summarise([tuple(correct(grade(p, i)) for p in people) for i in both])
    (SIX_OUT / "agreement.json").write_text(json.dumps(out, indent=1) + "\n")
    (Path(__file__).parent / "results" / "HUMAN_SIX.json").write_text(json.dumps(six_summary(key, people, out), indent=1) + "\n")
    print(json.dumps(out, indent=1))


# A third person (maintainer, 2026-12-22): every answer of both samples, so each has a verdict from someone who is not the author.
THIRD = OUT / "third"


def build_third():
    """Public answers first (the synthetic histories and the six people), the maintainer's own histories last."""
    key = json.loads((OUT / "key.json").read_text())
    six = [dict(id=x["id"], question=x["question"], required=x["required"], superseded=x["superseded"], expect_abstention=x["never_discussed"],
                sources=x["sources"], answer=x["answer"], claims=[dict(text=c["claim"], nearest=c["closest_passages"]) for c in x["claims"]])
           for x in json.loads((SIX_OUT / "grader-1.json").read_text())["items"]]         # the empty form: nobody's verdict is in it
    main = page_items()
    public = [it for it in main if key[it["id"]]["history"] in SYNTHETIC_SET] + six
    private = [it for it in main if key[it["id"]]["history"] not in SYNTHETIC_SET]
    rng = random.Random(SEED + 38)
    rng.shuffle(public)
    rng.shuffle(private)
    order = public + private
    instructions = [f"You are checking {len(order)} answers an assistant gave about someone's past chats. " + SIX_INSTRUCTIONS[0].split(". ", 1)[1],
                    SIX_INSTRUCTIONS[1].replace("the other grader until both files are finished", "the other graders until every file is finished"),
                    *(x for x in SIX_INSTRUCTIONS[2:-1] if not x.startswith("NOTE")), "The note is optional: use it for anything odd, such as a wrong key.",
                    "Use \"Can't tell\" only when you really cannot decide. When you finish, press \"Export verdicts (JSON)\" and send the file back."]
    THIRD.mkdir(parents=True, exist_ok=True)
    out = THIRD / "grade-third.html"
    words = {"YOUR_GRADE: write": "Your grade: choose", "fill YOUR_DECLINED with yes or no": "answer yes or no below it", "fill YOUR_ANSWER": "choose",
             "YOUR_GRADE": "your grade", "not_stated": "not stated", "closest_passages": "the closest passages", "cant_tell": "can't tell",
             "If never_discussed is true, the thing": "If the page says the reference expects \"never discussed\", the thing"}
    text = "\n\n".join(instructions)
    for a, b in words.items():
        text = text.replace(a, b)
    out.write_text(page(order, text, store="judge-check-third", download="third-verdicts.json")
                   .replace("The judge's rubric (grade with the same rules)", "Instructions (read first)"))
    print(f"{len(public)} public + {len(private)} from the maintainer's histories → {out}")


def against_judge(key, person):
    """One person's verdicts on the author's histories beside the judge's, correct or not: answers, the same, judge stricter, judge looser."""
    pairs = [((person.get(i) or {}).get("grade"), k["judge_grade"]) for i, k in key.items() if k["history"] not in SYNTHETIC_SET]
    pairs = [(a == "correct", b == "correct") for a, b in pairs if a in GRADES]
    return dict(answers=len(pairs), agree=sum(a == b for a, b in pairs), judge_withheld=sum(a > b for a, b in pairs), judge_gave=sum(b > a for a, b in pairs))


def agree_all():
    """Both rounds of the hand check together: FINAL's sample (the author and a second person) and the six people's 60 (two people).
    One pair is one person's verdict on one answer, correct or not, beside the judge's; intervals resample answers, each with all its verdicts."""
    load = lambda p: json.loads(p.read_text())
    correct = lambda g: "correct" if g == "correct" else "not correct"
    third = load(THIRD / "third-verdicts.json") if (THIRD / "third-verdicts.json").exists() else {}
    rounds = [(load(OUT / "key.json"), [load(OUT / "verdicts.json"), second_verdicts(), third]),
              (load(SIX_OUT / "key.json"), [*(read_six(SIX_OUT / f"grader-{n}-verdicts.json") for n in (1, 2)), third])]
    answers, between = [], []
    for key, people in rounds:
        for i, k in key.items():
            mine = [correct(g) for g in ((p.get(i) or {}).get("grade") for p in people) if g in GRADES]
            if mine:
                suite = "six people" if k["history"] in SIX else "synthetic" if k["history"] in SYNTHETIC_SET else "private"
                answers.append((suite, k["condition"].replace("bare_vector", "vector").replace("bare_dated", "vector").replace("long_dated", "long").replace("long_context", "long"),
                                correct(k["judge_grade"]), mine))
                between += itertools.combinations(mine, 2)

    def pooled(rows):
        flat = lambda rs: [(m, j) for _, _, j, ms in rs for m in ms]
        share = lambda ps: sum(a == b for a, b in ps) / len(ps)
        kap = lambda ps: kappa([a for a, _ in ps], [b for _, b in ps])
        rng, boots = random.Random(SEED), {share: [], kap: []}
        for _ in range(RESAMPLES):
            ps = flat([rows[rng.randrange(len(rows))] for _ in rows])
            for f, v in boots.items():
                x = f(ps)
                if x is not None:
                    v.append(x)
        ci = lambda v: [round(sorted(v)[int(0.025 * len(v))], 4), round(sorted(v)[int(0.975 * len(v)) - 1], 4)]
        ps = flat(rows)
        return dict(answers=len(rows), verdicts=len(ps), agree=sum(a == b for a, b in ps), agreement=round(share(ps), 4), agreement_ci95=ci(boots[share]),
                    kappa=round(kap(ps), 4), kappa_ci95=ci(boots[kap]),
                    judge_withheld=sum(a == "correct" != b for a, b in ps), judge_gave=sum(b == "correct" != a for a, b in ps))

    res = dict(all=pooled(answers), by_suite={s: pooled([a for a in answers if a[0] == s]) for s in ("synthetic", "private", "six people")},
               by_system={c: pooled([a for a in answers if a[1] == c]) for c in sorted({a[1] for a in answers})}, between_people=summarise(between),
               private_by_person={who: against_judge(rounds[0][0], rounds[0][1][n]) for n, who in enumerate(("author", "second"))})
    (Path(__file__).parent / "results" / "HUMAN_ALL.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("action", choices=("build", "agree", "build-second", "build-second-v2", "build-rest", "agree-second", "build-third", "build-six", "agree-six", "agree-all"))
    p.add_argument("file", nargs="*")
    a = p.parse_args()
    one = a.file[0] if a.file else None
    {"build": lambda: build(), "agree": lambda: agree(one), "build-second": build_second, "build-second-v2": build_second_v2, "build-rest": build_rest,
     "agree-second": lambda: agree_second(one), "build-third": build_third, "build-six": build_six, "agree-six": lambda: agree_six(a.file), "agree-all": agree_all}[a.action]()


if __name__ == "__main__":
    main()
