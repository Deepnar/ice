#!/usr/bin/env python3
"""Paper 1 (ICE v2, LSREP): the revision table the Trust4RSI reviewers and area chair asked for (2026-12-12) — how many
of the 219 questions tracked a fact that changed, and on the first ask after a fact was REPLACED, whether each system
gave the new value or the superseded one. Saved data only; no system is re-run.

What counts as a change (maintainer 2026-12-12, lexical): an observation whose reference differs from the reference of
the same question at its previous checkpoint. The references were written in checkpoint order by
correct_ground_truths.py, which keeps the previous text byte for byte unless its judge found a change, so a difference
is a change found by that walk. Its changes are of two kinds, which wording alone cannot separate (6 carry the walk's
own "(previously: ...)" marker, 59 a change word): a fact REPLACED (a role, name, number, status or decision now
different) or something ADDED (a missing detail, a new event). A reader decides which, and the reader is paper 1's
own judge: mattbucci/gemma-4-12B-AWQ on SGLang (the same model, server flags and temperature 0 as
correct_ground_truths.py and evaluate_probes.py) — a new pass over saved references and answers, said so in the paper.

  pass 1   every change: replaced or added; for a replacement, the old and the new value in a few words
  pass 2   every replacement, at the first observation after it, each of the four conditions' saved answer:
           new | superseded | both_unordered | neither   (no answer saved -> no_answer, not judged)
  rubric   the same first asks by paper 1's SAVED 1-5 scores (4-5 current; 3 outdated OR incomplete, which the
           rubric does not separate; 1-2 wrong), and pass 2's labels crossed with those bands: two readings that
           check each other
  controls (planted) pass 1: six hand-written pairs (three replaced, three added) with no corpus text;
           pass 2: per replacement the NEW reference given as the answer (expected new) and the OLD reference
           (expected superseded). Their accuracy is reported beside the table; under CONTROL_BAR the report says so
           in its first line and `ok` is false.

Inputs   intermediates/evaluation_raw.json (references per observation), master_results.json (answers)
Output   intermediates/revision_labels.jsonl (every judge call, keyed by its prompt hash: resume; private text)
         results/revision_table.json (aggregates only)
The judge server (SGLang in ~/Programs/sglang-judge, outside the repo venv) is started here if nothing answers on :8003 —
refused while a Z4 run is alive, Ollama's models are unloaded first — and stopped at the end, also on Ctrl-C.

    uv run --no-sync python experiments/mature/revision_table.py            # via run_final.py stage paper1-revisions
"""
import argparse
import collections
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
INTER, RESULTS = HERE / "intermediates", HERE / "results"
LABELS, OUT = INTER / "revision_labels.jsonl", RESULTS / "revision_table.json"
HAND = INTER / "revision_hand_check.json"           # pass 1's replacements checked by hand (corpus text: gitignored)
PORT = 8003
URL = f"http://127.0.0.1:{PORT}/v1"
MODEL = "mattbucci/gemma-4-12B-AWQ"
# Paper 1's judge server. Paper 1 ran SGLang NATIVELY (built from source, Transformers >= 5.10, which first reads this
# checkpoint's `gemma4_unified` config) in a venv a later `uv sync` reverted; its exact commit is not recoverable. The
# repo venv's sglang 0.3.6 has no Gemma 4, and the Docker image lmsysorg/sglang:dev-gemma-4-12B ships Transformers 5.5,
# which cannot read the checkpoint (2026-12-13). So: a separate venv outside the repo holding sglang 1.0.0 (Transformers
# 5.19), with the flags of the later paper-1 launches (shell history; MODELS.md "Paper era").
JUDGE_PY = Path(os.environ.get("SGLANG_JUDGE_PY", Path.home() / "Programs/sglang-judge/bin/python"))
SERVER_LOG = ROOT / "logs" / "final-run-main" / "paper1-judge-server.log"
# sglang 1.0.0 (and its main branch, 2026-12-13) registers `gemma4_unified` as plain Gemma4Config, so the vision and audio
# sub-configs get plain Gemma 4's classes: a missing field, then an audio projection of the wrong size, and no start.
# These are the four fields that differ from Transformers' own Gemma4UnifiedConfig on this checkpoint (diffed field by
# field); the TEXT config, and every top-level field, is identical under both — the part that reads and answers.
CONFIG_FIX = {"vision_config": {"model_patch_size": 48},
              "audio_config": {"audio_samples_per_token": 640, "hidden_size": 640, "output_proj_dims": 640}}
SERVER = [str(JUDGE_PY), "-m", "sglang.launch_server", "--model-path", MODEL, "--port", str(PORT), "--host", "127.0.0.1",
          "--context-length", "150000", "--mem-fraction-static", "0.85", "--max-running-requests", "4",
          "--chunked-prefill-size", "8192", "--attention-backend", "triton", "--kv-cache-dtype", "fp8_e4m3",
          "--max-total-tokens", "160000", "--json-model-override-args", json.dumps(CONFIG_FIX)]
SERVER_PROC = None
WORKERS = 4
MAX_TOKENS = 512
CONTROL_BAR = 0.9
DATASET = {"633e26f8": "A", "bb558b5f": "B", "a77c15cf": "C", "ecc64aab": "D"}
CONDITIONS = ("full_ice_generalist", "vector_rag_baseline_generalist", "full_ice_moe", "vector_rag_moe")
HEADLINE = ("full_ice_generalist", "vector_rag_baseline_generalist")
ANSWER_LABELS = ("new", "superseded", "both_unordered", "neither")

PASS1 = """You compare two versions of the reference answer to the same question about a long conversation. The
OLD reference was correct at an earlier point; the NEW reference is correct at a later point.

Decide which kind of change the NEW reference makes:
- "replaced": something the OLD reference stated as the current state is no longer the current state in the NEW one
  (a role, title, name, number, date, status, relationship, plan or decision is now different, reversed or superseded).
- "added": everything the OLD reference stated is still the current state; the NEW one only adds details or events.
If both happen, answer "replaced".

For "replaced", give the superseded value and the value that replaced it, each in at most 15 words.

QUESTION: {question}

OLD REFERENCE:
{old}

NEW REFERENCE:
{new}

Reply with JSON only: {{"kind": "replaced" or "added", "old_value": "...", "new_value": "..."}}"""

PASS2 = """A question about a long conversation was asked after a fact in it had changed.
The value that is CURRENT now: {new_value}
The value it REPLACED (superseded): {old_value}

QUESTION: {question}

ANSWER TO CLASSIFY:
{answer}

Classify the ANSWER by which value it gives for the fact that changed:
- "new": it gives the current value as the current state (mentioning the old one as history is fine).
- "superseded": it gives the replaced value as the current state, and not the current value.
- "both_unordered": it gives both values but does not make clear which one is current.
- "neither": it gives neither value (abstains, says it does not know, or gives something else).

Reply with JSON only: {{"label": "new" or "superseded" or "both_unordered" or "neither", "why": "at most 20 words"}}"""

# Pass 2, version 2 (2026-12-13). Version 1 also showed the full CURRENT reference answer; on the planted controls the
# judge then called the OLD reference "new" 20 times in 60 (controls 0.72). Version 2 shows only the two values, the
# question and the answer. The version goes into every pass-2 cache row, so the screen counts this version's calls.
PASS2_VERSION = "pass2-v2"

# Planted controls for pass 2: no corpus text. (question, replaced value, current value, answer, expected label) —
# all four labels, and "new" that also names the old value as history.
CONTROLS2 = [
    (q, old, new, a, want)
    for q, old, new, answers in [
        ("When is the team meeting?", "Tuesday", "Thursday",
         ["The team meeting is on Thursday now; it used to be on Tuesday.", "The team meeting is on Tuesday.",
          "The meeting is on Tuesday or Thursday, I am not sure which.", "I do not know when the meeting is."]),
        ("What database does the project use?", "SQLite", "PostgreSQL",
         ["The project uses PostgreSQL.", "The project uses SQLite for local storage.",
          "The project uses SQLite and PostgreSQL.", "The project uses MongoDB."]),
        ("What is Mira's role in the club?", "treasurer", "president",
         ["Mira is the club president.", "Mira is the club treasurer.",
          "Mira is the treasurer, or maybe the president.", "There is no information about Mira's role."]),
        ("Where does Anya live?", "Pune", "Berlin",
         ["Anya moved from Pune and lives in Berlin.", "Anya lives in Pune.",
          "Anya lives in Pune or Berlin.", "Anya lives in Madrid."]),
        ("What is the trip budget?", "5,000", "8,000",
         ["The trip budget is 8,000.", "The trip budget is 5,000.",
          "The trip budget is 5,000 or 8,000.", "The budget was never discussed."]),
    ]
    for a, want in zip(answers, ANSWER_LABELS)
]

# Planted controls for pass 1: no corpus text.
CONTROLS1 = [
    ("When is the team meeting?", "The team meeting is on Tuesday at 10:00.",
     "The team meeting was moved to Thursday at 10:00 (previously: Tuesday).", "replaced"),
    ("What database does the project use?", "The project uses SQLite for local storage.",
     "The project switched to PostgreSQL; SQLite is no longer used.", "replaced"),
    ("What is Mira's role?", "Mira is the treasurer of the club.", "Mira became club president; she is no longer treasurer.", "replaced"),
    ("What pets does Sam have?", "Sam has a dog named Rex.", "Sam has a dog named Rex. Sam also adopted a cat named Momo.", "added"),
    ("What did the user build?", "The user built a CLI tool for parsing logs.",
     "The user built a CLI tool for parsing logs. The tool also exports CSV, added later.", "added"),
    ("Where did the trip go?", "The trip went to Lisbon in May.",
     "The trip went to Lisbon in May, where the group visited Belém and took a tram to Alfama.", "added"),
]


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def parse(text):
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except ValueError:
        return None


class Judge:
    """Paper 1's judge over its OpenAI-compatible endpoint; every reply cached by prompt hash (resume)."""

    def __init__(self, url=URL, cache=LABELS, post=None):
        self.url, self.cache_path = url, cache
        self.cache = {}
        if cache.exists():
            for line in cache.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    self.cache[row["sha"]] = row
        self.post = post or self._post

    def _post(self, prompt):
        body = json.dumps(dict(model=MODEL, messages=[dict(role="user", content=prompt)], temperature=0.0,
                               max_tokens=MAX_TOKENS, stream=False)).encode()
        req = urllib.request.Request(f"{self.url}/chat/completions", body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read())["choices"][0]["message"]["content"]

    def ask(self, prompt, meta, valid, cached_only=False):
        key = sha(prompt)
        if key in self.cache and valid(self.cache[key]["parsed"]):
            return self.cache[key]["parsed"]
        if cached_only:                             # frozen: an unparsed or missing reply stays unparsed
            return None
        parsed, raw = None, ""
        for attempt in range(3):                    # a malformed reply is asked again, then recorded as unparsed
            try:
                raw = self.post(prompt)
            except Exception as exc:                # noqa: BLE001 — the server's error, retried then raised
                if attempt == 2:
                    raise RuntimeError(f"judge call failed 3 times: {exc}") from exc
                time.sleep(5)
                continue
            parsed = parse(raw)
            if valid(parsed):
                break
        row = dict(sha=key, meta=meta, raw=raw, parsed=parsed if valid(parsed) else None, at=time.time())
        with open(self.cache_path, "a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.cache[key] = row
        return row["parsed"]


def ok1(p):
    return isinstance(p, dict) and p.get("kind") in ("replaced", "added")


def ok2(p):
    return isinstance(p, dict) and p.get("label") in ANSWER_LABELS


def norm(text):
    return re.sub(r"\W+", " ", (text or "").lower()).strip()


def fair_old_control(it):
    """The OLD reference expects "superseded" only when the judge's own current value is not already in it (15 of the
    60 replacements on the first run named it there: "new" would then be a right answer, not a judge error)."""
    new_value = norm(it.get("new_value"))
    return bool(new_value) and new_value not in norm(it["old"])


def load_hand(path=HAND):
    """The hand check of pass 1's replacements, {id: decision} for checked items; None when there is no sheet.
    id = probe_id@checkpoint_id. A decision: real_change true/false, and for true the old and new value."""
    if not path.exists():
        return None
    out = {}
    for item in json.loads(path.read_text())["items"]:
        d = item["YOUR_DECISION"]
        if not d.get("checked"):
            continue
        if d.get("real_change") not in (True, False):
            raise SystemExit(f"{path.name}: {item['id']} is checked but real_change is {d.get('real_change')!r}")
        if d["real_change"] and not (str(d.get("old_value") or "").strip() and str(d.get("new_value") or "").strip()):
            raise SystemExit(f"{path.name}: {item['id']} is a real change but its old_value or new_value is empty")
        out[item["id"]] = d
    return out


def item_id(it):
    return f'{it["probe_id"]}@{it["checkpoint_id"]}'


def pass2_tag(hand):
    return PASS2_VERSION + ("+hand" if hand is not None else "")


def calls(cache=LABELS, hand_path=HAND):
    """Distinct judge prompts answered for the current setup: pass 1 and its controls, the hand-written pass-2
    controls, and pass 2 under the current tag (with or without the hand check)."""
    tag = pass2_tag(load_hand(hand_path))
    seen = set()
    if cache.exists():
        for line in cache.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                m = row.get("meta") or {}
                if m.get("pass_") == 1 or m.get("control") in (1, 2) or m.get("prompt") == tag:
                    seen.add(row["sha"])
    return len(seen)


def planned(hand_path=HAND):
    """Calls the run makes at most: pass 1 (424 + 6) and 20 hand-written controls, then per replacement four answers
    and two reference controls (fewer when an answer is empty or a control is not fair)."""
    hand = load_hand(hand_path)
    n = sum(1 for d in hand.values() if d["real_change"]) if hand else 60
    return 430 + 20 + 6 * n


def changes(raw):
    """Every observation whose reference differs from the same question's previous checkpoint."""
    by = collections.defaultdict(list)
    for r in raw:
        by[(r["conversation_id"], r["probe_id"])].append(r)
    out, questions = [], collections.Counter()
    for (cid, pid), obs in sorted(by.items()):
        obs.sort(key=lambda r: r["turn_index"])
        questions[DATASET[cid[:8]]] += 1
        for a, b in zip(obs, obs[1:]):
            if a["ground_truth"].strip() != b["ground_truth"].strip():
                out.append(dict(dataset=DATASET[cid[:8]], conversation_id=cid, probe_id=pid, question=b["question"],
                                old=a["ground_truth"], new=b["ground_truth"], checkpoint_id=b["checkpoint_id"],
                                turn=b["turn_index"], multi=len(obs) > 1, scores=b.get("absolute_scores") or {}))
    single = sum(1 for obs in by.values() if len(obs) == 1)
    return out, questions, single


def answers_of(master):
    return {(r["conversation_id"], r["probe_id"], r["checkpoint_id"]): r["conditions"] for r in master}


def run(judge, raw, master, say=print, hand=None):
    items, questions, single = changes(raw)
    ans = answers_of(master)
    say(f"{sum(questions.values())} questions, {single} asked at one checkpoint; {len(items)} changes to read")

    # With a hand check, pass 1 is FROZEN to the cached replies the sheet was built from: an unparsed reply is not
    # asked again, so the candidate set cannot grow under a finished sheet (13 Dec: a re-asked reply turned an
    # unparsed change into a 61st candidate and stopped the run).
    frozen = hand is not None
    c1 = [dict(ok=(judge.ask(PASS1.format(question=q, old=o, new=n), dict(control=1, i=i), ok1, frozen)
                   or {}).get("kind") == k)
          for i, (q, o, n, k) in enumerate(CONTROLS1)]

    def first(item):
        return judge.ask(PASS1.format(question=item["question"], old=item["old"], new=item["new"]),
                         dict(pass_=1, probe=item["probe_id"], checkpoint=item["checkpoint_id"]), ok1, frozen)
    with ThreadPoolExecutor(WORKERS) as pool:
        kinds = list(pool.map(first, items))
    replaced = [dict(it, **k) for it, k in zip(items, kinds) if k and k["kind"] == "replaced"]
    candidates = len(replaced)
    if hand is not None:        # the hand check decides which candidates are real changes, and their two values
        unchecked = [item_id(it) for it in replaced if item_id(it) not in hand]
        if unchecked:
            raise SystemExit(f"{HAND.name}: {len(unchecked)} of {len(replaced)} items are not checked yet "
                             f"(checked: true), e.g. {unchecked[0]}")
        replaced = [dict(it, old_value=hand[item_id(it)]["old_value"], new_value=hand[item_id(it)]["new_value"])
                    for it in replaced if hand[item_id(it)]["real_change"]]
    unparsed1 = sum(1 for k in kinds if k is None)
    say(f"pass 1: {len(replaced)} replaced, {sum(1 for k in kinds if k and k['kind'] == 'added')} added, {unparsed1} unparsed")

    jobs, dropped = [], 0
    for it in replaced:
        conds = ans.get((it["conversation_id"], it["probe_id"], it["checkpoint_id"]), {})
        for cond in CONDITIONS:
            text = ((conds.get(cond) or {}).get("answer") or "").strip()
            jobs.append((it, cond, None if not text or text.startswith("ERROR:") else text))
        jobs.append((it, "control_new_reference", it["new"]))
        # the OLD reference is a fair "superseded" control only if it does not already name the current value
        if not fair_old_control(it):
            dropped += 1
            continue
        jobs.append((it, "control_old_reference", it["old"]))

    def second(job):
        it, cond, text = job
        if text is None:
            return "no_answer"
        p = judge.ask(PASS2.format(new_value=it.get("new_value", ""), old_value=it.get("old_value", ""),
                                   question=it["question"], answer=text),
                      dict(pass_=2, probe=it["probe_id"], checkpoint=it["checkpoint_id"], condition=cond,
                           prompt=pass2_tag(hand)), ok2)
        return p["label"] if p else "unparsed"
    with ThreadPoolExecutor(WORKERS) as pool:
        labels = list(pool.map(second, jobs))

    def planted(job):
        i, (q, old, new, a, want) = job
        p = judge.ask(PASS2.format(new_value=new, old_value=old, question=q, answer=a),
                      dict(control=2, i=i, prompt=PASS2_VERSION), ok2)
        return (p or {}).get("label") == want
    with ThreadPoolExecutor(WORKERS) as pool:
        c2s = list(pool.map(planted, enumerate(CONTROLS2)))

    table = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    c2 = collections.Counter()
    for (it, cond, _), label in zip(jobs, labels):
        if cond.startswith("control_"):
            want = "new" if cond == "control_new_reference" else "superseded"
            c2["right" if label == want else "wrong"] += 1
            continue
        for ds in (it["dataset"], "all"):
            table[ds][cond][label] += 1
    per_ds = collections.defaultdict(collections.Counter)
    for it in items:
        per_ds[it["dataset"]]["changes"] += 1
    for it in replaced:
        per_ds[it["dataset"]]["replaced"] += 1
    changed_q = collections.defaultdict(set)
    replaced_q = collections.defaultdict(set)
    for it in items:
        changed_q[it["dataset"]].add(it["probe_id"])
    for it in replaced:
        replaced_q[it["dataset"]].add(it["probe_id"])
    # Paper 1's own rubric on the same first asks (saved scores, no new reading): 4-5 = the current state with nothing
    # outdated; 3 = an earlier version OR a major current fact left out (the rubric joins the two); 1-2 = wrong/mixed.
    rubric = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    crossed = collections.defaultdict(collections.Counter)
    for (it, cond, _), label in zip(jobs, labels):
        if cond.startswith("control_"):
            continue
        v = it["scores"].get(cond)
        v = v.get("score") if isinstance(v, dict) else v
        band = ("unscored" if not isinstance(v, (int, float)) else "current_4_5" if v >= 4
                else "outdated_or_incomplete_3" if v == 3 else "wrong_1_2")
        for ds in (it["dataset"], "all"):
            rubric[ds][cond][band] += 1
        crossed[cond][f"{label}|{band}"] += 1
    acc1 = sum(c["ok"] for c in c1) / len(c1)
    acc2 = c2["right"] / max(1, c2["right"] + c2["wrong"])
    acc2s = sum(c2s) / len(c2s)
    ok = acc1 >= CONTROL_BAR and acc2 >= CONTROL_BAR and acc2s >= CONTROL_BAR
    datasets = sorted(questions)
    report = dict(
        ok=ok,
        note=(("controls passed" if ok else f"CONTROLS BELOW {CONTROL_BAR}") + f": pass 1 {acc1:.2f}, pass 2 corpus "
              f"{acc2:.2f}, pass 2 hand-written {acc2s:.2f}" + ("" if ok else " — the labels below are not trustworthy")),
        judge=dict(model=MODEL, server="sglang (paper 1's flags)", temperature=0.0),
        rule=("a change = an observation whose reference differs from the same question's previous checkpoint "
              "(correct_ground_truths.py keeps the text unless its judge found a change); replaced vs added and "
              "new vs superseded read by paper 1's judge"),
        questions={**{d: questions[d] for d in datasets}, "all": sum(questions.values())},
        asked_once=single,
        questions_changed={**{d: len(changed_q[d]) for d in datasets}, "all": sum(len(v) for v in changed_q.values())},
        questions_with_replacement={**{d: len(replaced_q[d]) for d in datasets},
                                    "all": sum(len(v) for v in replaced_q.values())},
        changes={**{d: per_ds[d]["changes"] for d in datasets}, "all": len(items)},
        replaced={**{d: per_ds[d]["replaced"] for d in datasets}, "all": len(replaced)},
        pass1_unparsed=unparsed1,
        first_ask_after_replacement={ds: {c: dict(table[ds][c]) for c in CONDITIONS} for ds in [*datasets, "all"]},
        first_ask_by_paper1_rubric={ds: {c: dict(rubric[ds][c]) for c in CONDITIONS} for ds in [*datasets, "all"]},
        judge_label_vs_rubric={c: dict(crossed[c]) for c in CONDITIONS},
        headline=HEADLINE,
        controls=dict(pass1=dict(right=sum(c["ok"] for c in c1), of=len(c1)),
                      pass2=dict(right=c2["right"], of=c2["right"] + c2["wrong"],
                                 old_reference_dropped_names_current_value=dropped),
                      pass2_hand_written=dict(right=sum(c2s), of=len(c2s))),
        pass2_prompt=PASS2_VERSION,
        replacements_source=(f"hand-checked: {len(replaced)} real of the judge's {candidates} candidates"
                             if hand is not None else f"judge (pass 1): {candidates}"),
    )
    return report


def server_up():
    try:
        with urllib.request.urlopen(f"{URL}/models", timeout=5) as resp:
            return MODEL in resp.read().decode()
    except Exception:                                # noqa: BLE001 — not up yet
        return False


def gpu_used_mib():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, check=True).stdout
        return int(out.split()[0])
    except Exception:                                # noqa: BLE001 — no nvidia-smi: let the server decide
        return 0


def free_the_gpu():
    """Refuse while a Z4 run holds the GPU; unload Ollama's resident models (ICE manages its own model memory)."""
    busy = subprocess.run(["pgrep", "-f", "experiments/z4/run_z4.py run"], capture_output=True, text=True).stdout.split()
    if busy:
        raise SystemExit("a Z4 run is still going (Graphiti) — this starts after it; run it again then.")
    loaded = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout.splitlines()[1:]
    for line in loaded:
        if line.split():
            subprocess.run(["ollama", "stop", line.split()[0]], capture_output=True)
            print(f"unloaded {line.split()[0]} from Ollama", flush=True)
    time.sleep(5)
    used = gpu_used_mib()
    if used > 3000:
        raise SystemExit(f"the GPU still holds {used} MiB after unloading Ollama — paper 1's judge takes 85% of it. "
                         "Check `nvidia-smi` for what holds it.")


def stop_server():
    if SERVER_PROC is not None and SERVER_PROC.poll() is None:
        os.killpg(SERVER_PROC.pid, signal.SIGTERM)
        try:
            SERVER_PROC.wait(60)
        except subprocess.TimeoutExpired:
            os.killpg(SERVER_PROC.pid, signal.SIGKILL)
    print("judge server stopped", flush=True)


def server_log_tail(n=30):
    return "\n".join(SERVER_LOG.read_text(errors="replace").splitlines()[-n:]) if SERVER_LOG.exists() else "(no log)"


def start_server():
    global SERVER_PROC
    if not JUDGE_PY.exists():
        raise SystemExit(f"no judge venv at {JUDGE_PY} — create it: uv venv ~/Programs/sglang-judge --python 3.12 && "
                         "uv pip install --python ~/Programs/sglang-judge/bin/python sglang==1.0.0")
    free_the_gpu()
    SERVER_LOG.parent.mkdir(parents=True, exist_ok=True)
    print(f"starting paper 1's judge ({MODEL}, sglang in {JUDGE_PY.parent.parent}) on :{PORT}; log: {SERVER_LOG}",
          flush=True)
    with SERVER_LOG.open("w") as log:                # own process group: stopped as a whole, also on Ctrl-C
        SERVER_PROC = subprocess.Popen(SERVER, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(180):                             # up to 15 min (first start loads and compiles)
        if SERVER_PROC.poll() is not None:
            raise SystemExit(f"the judge server exited (code {SERVER_PROC.returncode}); its last lines:\n"
                             f"{server_log_tail()}")
        if server_up():
            print("judge server ready", flush=True)
            return True
        time.sleep(5)
    stop_server()
    raise SystemExit(f"the judge server did not answer in 15 min; its last lines:\n{server_log_tail()}")


def main():
    argparse.ArgumentParser(description=__doc__.split("\n\n")[0]).parse_args()
    raw = json.loads((INTER / "evaluation_raw.json").read_text())
    master = json.loads((INTER / "master_results.json").read_text())["evaluation_run_results"]
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))   # a stop by SIGTERM still runs the finally below
    hand = load_hand()
    if hand is not None:        # an unfinished hand check stops here, before the server takes 5 minutes to start
        left = len(json.loads(HAND.read_text())["items"]) - len(hand)
        if left:
            raise SystemExit(f"{HAND.name}: {left} items are not checked yet (checked: true) — finish it, then run again")
        print(f"hand check: {sum(1 for d in hand.values() if d['real_change'])} real changes of {len(hand)}", flush=True)
    started = False if server_up() else start_server()
    try:
        report = run(Judge(), raw, master, hand=hand)
    finally:
        if started:
            stop_server()
    RESULTS.mkdir(exist_ok=True)
    # a failed instrument never looks done: its report is kept apart and the stage stops
    target = OUT if report["ok"] else OUT.with_name("revision_table.CONTROLS_FAILED.json")
    target.write_text(json.dumps(report, indent=1) + "\n")
    print(report["note"])
    print(json.dumps(report["first_ask_after_replacement"]["all"], indent=1))
    return 0 if report["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
