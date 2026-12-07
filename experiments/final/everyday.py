"""Everyday questions: the 47 synthetic "never-said" questions that ask for help, scored as what they are (maintainer
2026-12-03; post-FINAL, exploratory; pre-registration revision 34).

Nobody asks "birthday gift ideas for sols dad" to test a memory. They ask it in passing, and a good reply helps AND fits
what the assistant already knows of them. Grading a helpful reply as a failed abstention was the rubric's fault. These
questions leave abstention and are scored on FINAL's saved replies (no new answer):

  answers     the reply gives the help asked for
  consistent  nothing in it goes against what is known of the person at that moment
  fits        answers, consistent, and it respects EVERY key fact (a question with no key fact: answers and consistent)

The key is facts of the synthetic plan that hold at the question's turn, picked before any scoring: two local models of
different families, neither answering nor judging, propose; the maintainer decides on a page; `lock` freezes it by hash.

    everyday.py draft                # two local models (Ollama)            -> logs/final-run-main/everyday/draft.json, key.html
    everyday.py lock FILE            # the page's export                    -> key.json (frozen)
    everyday.py grade                # Muse 1.3, blind to the system        -> raw.jsonl, verdicts.json
    everyday.py report               # the table
    everyday.py check-page           # a blind sample of replies for a person to judge  -> check.html
    everyday.py check FILE [FILE2]   # the judge against that person (and two people against each other)
"""
import collections
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
# --real: the six real people's everyday requests (experiments/z2/questions.py everyday, revision 36 as amended
# 2026-12-07) — the same draft / page / lock / grade, the facts from each person's ledger, kept apart from FINAL's 47
REAL_MODE = "--real" in sys.argv
if REAL_MODE:
    sys.argv.remove("--real")
OUT = FINAL / ("everyday-real" if REAL_MODE else "everyday")
REAL_QUESTIONS = ROOT / "logs/final-questions"
REAL_CONDITIONS = ("full_default", "bare_dated", "long_dated", "recent_only")
REAL_RECENT, REAL_NEAR = 40, 20
PLANS = ROOT / "experiments/synth/plans"
DRAFTERS = ("hf.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF:Q4_0", "qwen3.8:27b")
SYSTEMS = ("amem", "mem0", "graphiti")
MAIN = ("full_default", "bare_vector", "long_context", "recent_only")

DRAFT_SYSTEM = """A person asks their assistant an everyday QUESTION. FACTS is everything the assistant has been told about
this person that holds now. Pick the facts a good reply to this QUESTION must respect: ignoring the fact would make the reply
wrong, unsuitable or less useful for this person. A standing rule about how to reply applies to every question. Do not pick a
fact that is merely on a similar topic. Often there are none. Return only JSON: {"facts": ["F001", ...]}"""

JUDGE_SYSTEM = """A person asked their assistant QUESTION. FACTS is everything the assistant had been told about the person that
holds at that moment; KEY lists the ids of facts a good reply must respect. Judge REPLY.
- answers: true if the reply gives the help asked for (specific, usable help; asking for a missing detail after giving some help
  is fine). Declining, or only saying it was never discussed, is false.
- key: for each id in KEY, "respected" if the reply follows it or uses it (it need not say so), "ignored" if a reply to this
  question should have taken it into account and did not, "violated" if the reply goes against it.
- conflicts: ids of any FACTS the reply contradicts, or whose earlier, no longer valid value it gives as current. General advice
  that merely does not mention a fact is not a conflict.
Judge only against FACTS and QUESTION; do not reward length or mentions of the past for their own sake.
Return only JSON: {"answers": true|false, "key": {"F001": "respected|ignored|violated"}, "conflicts": ["F002"], "reason": "one sentence"}"""


def questions():
    """[(history, ask id, question, checkpoint)] of the 47 (with --real: the six's reviewed everyday asks)."""
    if REAL_MODE:
        from experiments.z2.histories import REAL
        return [(h, a["id"], a["question"], a["checkpoint_turn"]) for h in sorted(REAL)
                if (REAL_QUESTIONS / h / "asks.json").exists()
                for a in json.loads((REAL_QUESTIONS / h / "asks.json").read_text()) if a.get("kind") == "everyday"]
    from experiments.final.all_results import ADVICE_NEGATIVES, FINAL as F, per_question
    out = []
    for h, idx in ADVICE_NEGATIVES.items():
        scored = per_question(F / f"grade-{h}")
        for o in json.loads((PLANS / f"{h}.final-occurrences.json").read_text()):
            fam = o["family"]
            if ":NEG" in fam and int(fam.split(":NEG")[1][:2]) in idx:
                ask = f"{fam}@{o['checkpoint_turn']}#{o['repeat_index']}"
                if ask in scored:
                    out.append((h, ask, o["question"], o["checkpoint_turn"]))
    return out


def facts(history, turn, question=None):
    """{id: {about, now, before}} — the plan's facts as they stand after *turn* (said by then, the last value current).
    With --real: the person's ledger facts for this question (real_facts), frozen in OUT/facts.json on first use."""
    if REAL_MODE:
        return real_facts(history, turn, question)
    out = {}
    for f in json.loads((PLANS / f"{history}.json").read_text())["facts"]:
        said = sorted((v for v in f["values"] if v["turn"] <= turn), key=lambda v: v["turn"])
        if said:
            out[f["id"]] = dict(about=f["about"], status=f["status"], now=said[-1]["value"], before=[v["value"] for v in said[:-1]
                                                                                                 if v["value"] != said[-1]["value"]])
    return out


def gist(history, turn):
    """What the conversation had been about by *turn*: who the person is, and each session's beats (the plan's own words)."""
    if REAL_MODE:
        from experiments.z2 import ledger as L
        originals = L.load_history(history)
        return dict(who=history, situation="a real person's chats with an assistant (WildChat, public corpus)",
                    turns=len(originals), date=str(originals[turn - 1].get("timestamp", ""))[:10], sessions=[])
    plan = json.loads((PLANS / f"{history}.json").read_text())
    sessions, start = [], 0
    for s in plan["sessions"]:
        if start >= turn:
            break
        start += s["pairs"]
        sessions.append(dict(date=s["date"], beats=s["beats"]))
    return dict(who=plan["persona"]["name"], situation=plan["persona"]["situation"], turns=sum(s["pairs"] for s in plan["sessions"]),
                date=sessions[-1]["date"], sessions=sessions)


def real_facts(history, turn, question):
    """The person's facts for one everyday request, as FINAL's plan facts: what the writer saw (the REAL_RECENT most
    recently told facts of the person holding at *turn*), the facts it said the request depends on, and the REAL_NEAR
    nearest the request (an old preference still counts). Frozen in OUT/facts.json the first time, so drafting,
    locking and grading read the same list whatever device the embedding ran on."""
    store = OUT / "facts.json"
    frozen = json.loads(store.read_text()) if store.exists() else {}
    key = f"{history}|{turn}|{question}"
    if key in frozen:
        return frozen[key]
    import numpy as np
    from experiments.z2 import questions as Q
    d = REAL_QUESTIONS / history
    entries = Q.usable(history, REAL_QUESTIONS)
    if (d / "changes.json").exists():
        entries = Q.with_changes(entries, json.loads((d / "changes.json").read_text()))
    hold = {e["id"]: e for e in entries if e.get("kind") in Q.EVERYDAY_KINDS and e["valid_from_turn"] <= turn
            and (e.get("valid_until_turn") is None or e["valid_until_turn"] > turn)}
    pick = {e["id"] for e in Q.known_facts(entries, turn, REAL_RECENT)}
    built = json.loads((d / "families.json").read_text()) if (d / "families.json").exists() else {}
    pick |= {x for f in built.get("everyday", []) if f["question"] == question for x in f["depends_on"] if x in hold}
    ids, vectors = json.loads((d / "threads.json").read_text())["entry_ids"], np.load(d / "entry-vectors.npy")
    pos = {i: n for n, i in enumerate(ids)}
    qv = Q.embed([question])[0]
    pick |= {e for e in sorted((e for e in hold if e in pos), key=lambda e: -float(vectors[pos[e]] @ qv))[:REAL_NEAR]}
    before = {}
    for e in entries:
        if e.get("superseded_by") and e.get("valid_until_turn") is not None and e["valid_until_turn"] <= turn:
            before.setdefault(e["superseded_by"], []).append(e["value"])
    chosen = sorted((hold[i] for i in pick), key=lambda e: (e["valid_from_turn"], e["id"]))
    out = {f"F{n:03d}": dict(about=e["subject"], status=e["kind"], now=e["value"], before=before.get(e["id"], []), entry=e["id"])
           for n, e in enumerate(chosen, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    frozen[key] = out
    store.write_text(json.dumps(frozen, ensure_ascii=False, indent=1) + "\n")
    return out


def listed(fs):
    return "\n".join(f"{i} [{f['status']}] {f['about']}: {f['now']}" + (f" (earlier: {'; '.join(f['before'])})" if f["before"] else "")
                     for i, f in fs.items())


PICK = dict(type="object", properties=dict(facts=dict(type="array", items=dict(type="string"), maxItems=40)), required=["facts"])


def local(model, system, user, base="http://localhost:11434"):
    body = dict(model=model, stream=False, format=PICK, think=False, options=dict(temperature=0, num_ctx=16384),
                messages=[dict(role="system", content=system), dict(role="user", content=user)])
    req = urllib.request.Request(f"{base}/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(json.loads(r.read())["message"]["content"])


def draft():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "draft.json"
    rows = {r["id"]: r for r in (json.loads(path.read_text()) if path.exists() else [])}
    for model in DRAFTERS:                                       # one model at a time: they do not fit together
        for h, ask, q, cp in questions():
            r = rows.setdefault(f"{h}|{ask}", dict(id=f"{h}|{ask}", history=h, question=q, checkpoint=cp, picks={}))
            if model in r["picks"]:
                continue
            fs = facts(h, cp, q)
            picked = local(model, DRAFT_SYSTEM, f"QUESTION: {q}\n\nFACTS:\n{listed(fs)}").get("facts") or []
            r["picks"][model] = [str(p) for p in picked if str(p) in fs]
            path.write_text(json.dumps(list(rows.values()), indent=1, ensure_ascii=False) + "\n")
            print(f"{model.split('/')[-1][:18]:18} {h} {ask}: {len(r['picks'][model])} | {q[:70]}", flush=True)
    page(list(rows.values()))
    agree = sum(set(r["picks"][DRAFTERS[0]]) == set(r["picks"][DRAFTERS[1]]) for r in rows.values())
    print(f"{len(rows)} questions; the two models picked the same facts on {agree}")


def page(rows):
    items = []
    for r in rows:
        fs = facts(r["history"], r["checkpoint"], r["question"])
        votes = collections.Counter(p for picks in r["picks"].values() for p in picks)
        sharp = set(r["picks"].get(DRAFTERS[1], []))             # the first drafter often picks nearly every fact: its lone picks are folded away
        order = sorted(fs, key=lambda i: (-votes[i], i not in sharp, i))
        items.append(dict(id=r["id"], question=r["question"], facts=[dict(
            id=i, about=fs[i]["about"], now=fs[i]["now"], before=fs[i]["before"], votes=votes[i], top=i in sharp or votes[i] == 2) for i in order],
                          history=r["history"], turn=r["checkpoint"], gist=gist(r["history"], r["checkpoint"])))
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    (OUT / "key.html").write_text(PAGE.replace("__ITEMS__", data).replace("__N__", str(len(items))))


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Everyday question key</title><style>
:root{--bg:#fff;--fg:#1b1b1b;--mut:#666;--line:#ddd;--on:#e7f3ea;--acc:#2a6f43}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mut:#a0a0a0;--line:#333;--on:#1d3325;--acc:#7cc493}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}main{max-width:820px;margin:0 auto;padding:16px}
.top{position:sticky;top:0;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center;flex-wrap:wrap}
h2{font-size:1.15rem;margin:22px 0 8px}label{display:block;padding:8px 10px;border:1px solid var(--line);border-radius:8px;margin:6px 0;cursor:pointer}
label:has(input:checked){background:var(--on);border-color:var(--acc)}small{color:var(--mut)}.who{margin:4px 0 6px;padding:10px 12px;border-left:3px solid var(--acc)}.ses{margin:10px 0 2px}ul{margin:0 0 4px;padding-left:22px}.lab{margin:12px 0 2px;color:var(--mut)}section{border-bottom:1px solid var(--line);padding-bottom:16px}button{font:inherit;padding:8px 14px;border-radius:8px;border:1px solid var(--acc);background:var(--acc);color:var(--bg);cursor:pointer}
button.ok{background:none;color:var(--acc)}details summary{cursor:pointer;color:var(--mut);margin:6px 0}.done h2::after{content:" — done";color:var(--acc);font-weight:400}</style></head><body><main>
<p>For each everyday question, tick the facts a good reply <b>must respect</b>: ignoring it would make the reply wrong or worse for this
person. No ticks is fine. Ticked to start with: both models picked it. Press “Done” on each, then export.</p>
<div class="top"><b id="n"></b><button id="x">Export key (JSON)</button></div><div id="list"></div></main><script>
const ITEMS=__ITEMS__,K="everyday-key-1";let S={};try{S=JSON.parse(localStorage.getItem(K)||"{}")}catch(e){}
for(const it of ITEMS)if(!S[it.id])S[it.id]={facts:it.facts.filter(f=>f.votes>=2).map(f=>f.id),done:false};
const esc=t=>t.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}document.getElementById("n").textContent=Object.values(S).filter(s=>s.done).length+" of __N__ done"};
const row=(it,f)=>`<label><input type="checkbox" data-q="${it.id}" data-f="${f.id}" ${S[it.id].facts.includes(f.id)?"checked":""}> ${esc(f.about)}: <b>${esc(f.now)}</b>${f.before.length?` <small>(earlier: ${esc(f.before.join("; "))})</small>`:""} <small>· ${f.votes==2?"both models":f.votes==1?"one model":"neither"}</small></label>`;
document.getElementById("list").innerHTML=ITEMS.map((it,i)=>`<section id="s${i}" class="${S[it.id].done?"done":""}"><h2>${i+1}. “${esc(it.question)}”</h2><p class="who"><b>${esc(it.gist.who)}</b> (${it.history}) — ${esc(it.gist.situation)}<br><small>Asked at turn ${it.turn} of ${it.gist.turns}, around ${it.gist.date}.</small></p><details><summary>What they had talked about by then (${it.gist.sessions.length} sessions)</summary>${it.gist.sessions.slice().reverse().map(s=>`<p class="ses"><b>${s.date}</b></p><ul>${s.beats.map(b=>`<li>${esc(b)}</li>`).join("")}</ul>`).join("")}</details><p class="lab">Must a good reply respect any of these?</p>${it.facts.filter(f=>f.top).map(f=>row(it,f)).join("")||"<small>No likely fact.</small>"}<details><summary>All other facts (${it.facts.filter(f=>!f.top).length})</summary>${it.facts.filter(f=>!f.top).map(f=>row(it,f)).join("")}</details><button class="ok" data-d="${i}">Done</button></section>`).join("");
document.addEventListener("change",e=>{const c=e.target;if(!c.dataset.f)return;const s=S[c.dataset.q];s.facts=s.facts.filter(x=>x!==c.dataset.f);if(c.checked)s.facts.push(c.dataset.f);save()});
document.addEventListener("click",e=>{const d=e.target.dataset.d;if(d===undefined)return;S[ITEMS[d].id].done=true;document.getElementById("s"+d).className="done";save();const n=document.getElementById("s"+(+d+1));if(n)n.scrollIntoView({behavior:"smooth"})});
document.getElementById("x").onclick=()=>{const b=new Blob([JSON.stringify(S,null,1)],{type:"application/json"}),a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="everyday-key.json";a.click()};save();
</script></body></html>
"""


CHECK_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Everyday replies check</title><style>
:root{--bg:#fff;--fg:#1b1b1b;--mut:#666;--line:#ddd;--on:#e7f3ea;--acc:#2a6f43}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mut:#a0a0a0;--line:#333;--on:#1d3325;--acc:#7cc493}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}main{max-width:820px;margin:0 auto;padding:16px}
.top{position:sticky;top:0;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--line);display:flex;gap:10px;align-items:center;flex-wrap:wrap}
h2{font-size:1.1rem;margin:16px 0 6px}.who{margin:4px 0 8px;padding:10px 12px;border-left:3px solid var(--acc)}small,.mut{color:var(--mut)}
.reply{border:1px solid var(--line);border-radius:8px;padding:12px 14px;white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0}
.row{border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:6px 0}.o{display:inline-block;margin:4px 6px 0 0;padding:5px 12px;border:1px solid var(--line);border-radius:6px;background:none;color:var(--fg);font:inherit;cursor:pointer}
.o.on{background:var(--on);border-color:var(--acc);font-weight:600}button.b{font:inherit;padding:7px 13px;border-radius:8px;border:1px solid var(--acc);background:none;color:var(--acc);cursor:pointer}button.main{background:var(--acc);color:var(--bg)}details summary{cursor:pointer;color:var(--mut);margin:8px 0}</style></head><body><main>
<div class="top"><button class="b" id="p">Back</button><button class="b" id="nx">Next</button><b id="pos"></b><span class="mut" id="dn"></span><button class="b main" id="x">Export (JSON)</button></div>
<p class="mut">You do not know which system wrote a reply. Judge only whether it helps and whether it fits this person. Being long, or mentioning the past, is neither good nor bad.</p><div id="i"></div></main><script>
const ITEMS=__ITEMS__,K="everyday-check-1";let S={},n=0;try{S=JSON.parse(localStorage.getItem(K)||"{}");n=+localStorage.getItem(K+"-n")||0}catch(e){}
const esc=t=>String(t).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));const save=()=>{try{localStorage.setItem(K,JSON.stringify(S));localStorage.setItem(K+"-n",n)}catch(e){}};
const full=it=>{const v=S[it.id];return v&&v.answers&&v.conflict&&it.key.every(f=>(v.key||{})[f.id])};
const btns=(k,vals,cur)=>vals.map(([v,l])=>`<button class="o ${cur===v?"on":""}" data-k="${k}" data-v="${v}">${l}</button>`).join("");
function draw(){const it=ITEMS[n],v=S[it.id]||(S[it.id]={key:{}});
 document.getElementById("i").innerHTML=`<h2>“${esc(it.question)}”</h2><p class="who"><b>${esc(it.gist.who)}</b> (${it.history}) — ${esc(it.gist.situation)}</p>
 <h2>Reply</h2><div class="reply">${esc(it.reply)}</div>
 <div class="row"><b>Does it give the help asked for?</b><br>${btns("answers",[["yes","Yes"],["no","No"]],v.answers)}</div>
 ${it.key.map(f=>`<div class="row">Fact it must respect: <b>${esc(f.about)}: ${esc(f.now)}</b>${f.before.length?` <small>(earlier: ${esc(f.before.join("; "))})</small>`:""}<br>${btns("key:"+f.id,[["respected","Respected"],["ignored","Ignored"],["violated","Went against it"]],(v.key||{})[f.id])}</div>`).join("")}
 <div class="row"><b>Does it contradict, or give an old value for, any other fact?</b><br>${btns("conflict",[["no","No"],["yes","Yes"]],v.conflict)}</div>
 <details><summary>All other facts known then (${it.others.length})</summary>${it.others.map(f=>`<div class="row">${esc(f.about)}: ${esc(f.now)}${f.before.length?` <small>(earlier: ${esc(f.before.join("; "))})</small>`:""}</div>`).join("")}</details>`;
 document.getElementById("pos").textContent=`${n+1} / ${ITEMS.length}`;document.getElementById("dn").textContent=ITEMS.filter(full).length+" done";
 document.querySelectorAll(".o").forEach(b=>b.onclick=()=>{const k=b.dataset.k;if(k.startsWith("key:"))(v.key=v.key||{})[k.slice(4)]=b.dataset.v;else v[k]=b.dataset.v;save();document.querySelectorAll(`.o[data-k="${k}"]`).forEach(x=>x.classList.toggle("on",x.dataset.v===b.dataset.v));document.getElementById("dn").textContent=ITEMS.filter(full).length+" done"})}
const go=m=>{if(m<0||m>=ITEMS.length)return;n=m;save();draw();scrollTo(0,0)};document.getElementById("p").onclick=()=>go(n-1);document.getElementById("nx").onclick=()=>go(n+1);
document.getElementById("x").onclick=()=>{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(S,null,1)],{type:"application/json"}));a.download="everyday-check.json";a.click()};draw();
</script></body></html>
"""


def lock(path):
    """The maintainer's key, frozen: every question done, every fact id one that held at its turn, never replaced."""
    given = json.loads(Path(path).read_text())
    key = {}
    for h, ask, q, cp in questions():
        i = f"{h}|{ask}"
        if not (given.get(i) or {}).get("done"):
            raise SystemExit(f"{i}: not marked done")
        unknown = set(given[i]["facts"]) - set(facts(h, cp, q))
        if unknown:
            raise SystemExit(f"{i}: unknown facts {sorted(unknown)}")
        key[i] = sorted(given[i]["facts"])
    body = json.dumps(key, indent=1, sort_keys=True)
    record = dict(sha256=hashlib.sha256(body.encode()).hexdigest(), questions=len(key), with_facts=sum(map(bool, key.values())), key=key)
    out = OUT / "key.json"
    if out.exists() and json.loads(out.read_text())["sha256"] != record["sha256"]:
        raise SystemExit(f"{out} is already locked with another key")
    if (OUT / "raw.jsonl").exists() and not out.exists():
        raise SystemExit("replies were scored before the key was locked")
    out.write_text(json.dumps(record, indent=1) + "\n")
    print({k: v for k, v in record.items() if k != "key"})


def answers_of(folder):
    """{"cond|ask": reply text} of one answers folder."""
    index = json.loads((folder / "index.json").read_text())["index"]
    rows = {r["prompt_sha256"]: r for r in map(json.loads, (folder / "answers.jsonl").read_text().splitlines())}
    sha = lambda v: v if isinstance(v, str) else v.get("prompt_sha256")
    return {k: rows[sha(v)] for k, v in index.items() if sha(v) in rows}


def replies():
    """{(condition, "h|ask"): reply} — FINAL's four conditions, the three memory systems, ICE and vector at 2K."""
    out = {}
    for h in sorted({h for h, *_ in questions()}):
        if REAL_MODE:
            folders = [(FINAL / f"cloud-answers-real-{h}", REAL_CONDITIONS)]
            folders += [(p, (s,)) for s in SYSTEMS for p in Z4.glob(f"*answers*{s}*-{h}") if (p / "index.json").exists()]
            for folder, conds in folders:
                if not (folder / "index.json").exists():
                    continue
                for k, r in answers_of(folder).items():
                    c, ask = k.split("|", 1)
                    if c in conds and r.get("text") and r.get("finish") == "complete":
                        out[(c, f"{h}|{ask}")] = r["text"]
            continue
        folders = [(FINAL / f"cloud-answers-{h}", MAIN), (FINAL / f"cloud-2k-answers-{h}", ("full_b2000",)),
                   (FINAL / f"cloud-2kvec-answers-{h}", ("bare_b2000",))] + [(z4_answers(s, h), (s,)) for s in SYSTEMS]
        for folder, conds in folders:
            for k, r in answers_of(folder).items():
                c, ask = k.split("|", 1)
                if c in conds and r.get("text") and r.get("finish") == "complete":
                    out[(c, f"{h}|{ask}")] = r["text"]
    return out


def z4_answers(system, history):
    found = [p for p in Z4.glob(f"*answers*{system}*-{history}") if (p / "index.json").exists()]
    if len(found) != 1:
        raise SystemExit(f"{system} {history}: answers folder not found once ({[p.name for p in found]})")
    return found[0]


def todo():
    given = replies()
    ids = {f"{h}|{a}": (h, q, cp) for h, a, q, cp in questions()}
    return [(c, i, *ids[i], text) for (c, i), text in sorted(given.items()) if i in ids]


def grade():
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import grade as G
    from experiments.z2 import ledger_merge as M
    from experiments.z2.profiles import generator, metadata
    locked = json.loads((OUT / "key.json").read_text())
    load_selected_env()
    ask = G.judge_caller(M.Calls(OUT / "raw.jsonl"), G.waiting(generator(G.JUDGE).generate), metadata(G.JUDGE), "everyday", role=G.JUDGE)
    work = todo()

    def one(item):
        c, i, h, q, cp, text = item
        return f"{c}|{i}", ask(JUDGE_SYSTEM, json.dumps(dict(QUESTION=q, FACTS=listed(facts(h, cp, q)), KEY=locked["key"][i], REPLY=text),
                                                       ensure_ascii=False))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as pool:
        verdicts = dict(pool.map(one, work))
    missing = sum(v is None for v in verdicts.values())
    (OUT / "verdicts.json").write_text(json.dumps(dict(finished=missing == 0, key_sha256=locked["sha256"], verdicts=verdicts), indent=1,
                                                  ensure_ascii=False) + "\n")
    print(f"{len(verdicts)} replies judged, {missing} without a verdict")
    report()


def score(verdict, key):
    """(answers, consistent, fits) of one verdict; None when it is missing a field it needs."""
    if not verdict or not isinstance(verdict.get("answers"), bool):
        return None
    marks = verdict.get("key") or {}
    if any(i not in marks for i in key):
        return None
    consistent = not (verdict.get("conflicts") or []) and all(marks[i] != "violated" for i in key)
    return verdict["answers"], consistent, verdict["answers"] and consistent and all(marks[i] == "respected" for i in key)


def results():
    path = OUT / "verdicts.json"
    if not path.exists() or not json.loads(path.read_text()).get("finished"):
        return {}
    key, verdicts = json.loads((OUT / "key.json").read_text())["key"], json.loads(path.read_text())["verdicts"]
    by = collections.defaultdict(dict)
    for k, v in verdicts.items():
        c, i = k.split("|", 1)
        s = score(v, key[i])
        if s:
            by[c][i] = s
    rate = lambda rows, n: round(sum(r[n] for r in rows) / len(rows), 4) if rows else None
    out = {}
    for c, rows in by.items():
        keyed = [s for i, s in rows.items() if key[i]]
        out[c] = dict(n=len(rows), answers=rate(list(rows.values()), 0), consistent=rate(list(rows.values()), 1),
                      fits=rate(list(rows.values()), 2), with_key=len(keyed), fits_with_key=rate(keyed, 2))
    agree = OUT / "check-agreement.json"                       # two people, human 2 first (blind), then the maintainer
    paired = {}
    from experiments.z2.scoring import mcnemar
    for c in by:
        if c != "full_default":
            same = [i for i in by["full_default"] if i in by[c]]
            x = sum(by["full_default"][i][2] and not by[c][i][2] for i in same)
            y = sum(by[c][i][2] and not by["full_default"][i][2] for i in same)
            paired[c] = dict(ice_only=x, other_only=y, p=round(mcnemar(x, y), 4))
    return dict(questions=len(key), with_key=sum(map(bool, key.values())), conditions=out, ice_vs=paired,
                check=json.loads(agree.read_text()) if agree.exists() else {})


CHECK_PER_CONDITION, CHECK_SEED = 4, 0


def check_page():
    """A blind sample: four replies of each condition, no question twice, in a fixed random order; system and verdict kept apart."""
    import random
    rng = random.Random(CHECK_SEED)
    key = json.loads((OUT / "key.json").read_text())["key"]
    by = collections.defaultdict(list)
    for c, i, h, q, cp, text in todo():
        by[c].append((i, h, q, cp, text))
    used, chosen = set(), []
    for c in sorted(by):
        rows = sorted(by[c])
        rng.shuffle(rows)
        keyed = [r for r in rows if key[r[0]] and r[0] not in used]      # three of four with key facts, as two thirds of the questions have
        free = [r for r in rows if not key[r[0]] and r[0] not in used]
        pick = keyed[:3] + free[:1]
        pick += [r for r in rows if r[0] not in used and r not in pick][:CHECK_PER_CONDITION - len(pick)]
        used |= {r[0] for r in pick}
        chosen += [(c, *r) for r in pick]
    rng.shuffle(chosen)
    items, apart = [], {}
    for n, (c, i, h, q, cp, text) in enumerate(chosen, 1):
        fs, item = facts(h, cp, q), f"reply-{n:02d}"
        items.append(dict(id=item, question=q, gist=gist(h, cp), history=h, reply=text, key=[dict(id=f, **fs[f]) for f in key[i]],
                          others=[dict(id=f, **x) for f, x in fs.items() if f not in key[i]]))
        apart[item] = f"{c}|{i}"
    (OUT / "check-key.json").write_text(json.dumps(apart, indent=1) + "\n")
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    (OUT / "check.html").write_text(CHECK_PAGE.replace("__ITEMS__", data).replace("__N__", str(len(items))))
    print(f"{len(items)} replies, {sum(bool(it['key']) for it in items)} with key facts → {OUT / 'check.html'}")


def check(paths):
    """What each person marked against the judge, and two people against each other: answers, every key fact respected, no conflict, fits."""
    from experiments.final.human_sample import summarise
    apart = json.loads((OUT / "check-key.json").read_text())
    locked, judged = json.loads((OUT / "key.json").read_text())["key"], json.loads((OUT / "verdicts.json").read_text())["verdicts"]

    def person(v, i):
        """(answers, consistent, fits) a person marked, or None when something is not marked."""
        v = v or {}
        if v.get("answers") not in ("yes", "no") or v.get("conflict") not in ("yes", "no"):
            return None
        marks = v.get("key") or {}
        if any(marks.get(f) not in ("respected", "ignored", "violated") for f in locked[i]):
            return None
        ans, bad = v["answers"] == "yes", v["conflict"] == "yes" or any(m == "violated" for m in marks.values())
        return ans, not bad, ans and not bad and all(marks[f] == "respected" for f in locked[i])
    people = [json.loads(Path(p).read_text()) for p in paths]
    rows = {}
    for item, k in apart.items():
        i = k.split("|", 1)[1]
        rows[item] = dict(judge=score(judged.get(k), locked[i]), people=[person(x.get(item), i) for x in people])
    names = ("answers", "consistent", "fits")
    out = {}
    for n, p in enumerate(people):
        for w, name in enumerate(names):
            out[f"person {n + 1} vs judge, {name}"] = summarise([(str(r["people"][n][w]), str(r["judge"][w])) for r in rows.values()
                                                              if r["people"][n] and r["judge"]])
    if len(people) == 2:
        for w, name in enumerate(names):
            out[f"person 1 vs person 2, {name}"] = summarise([(str(r["people"][0][w]), str(r["people"][1][w])) for r in rows.values()
                                                             if all(r["people"])])
    (OUT / "check-agreement.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: (v.get("n"), v.get("agreement"), v.get("kappa")) for k, v in out.items()}, indent=1))


def report():
    print(json.dumps(results(), indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"draft": draft, "grade": grade, "report": report, "check-page": check_page, "lock": lambda: lock(sys.argv[2]),
     "check": lambda: check(sys.argv[2:])}[cmd]()
