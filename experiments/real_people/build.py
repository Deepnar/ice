"""Six real people's conversations as LSREP histories (pre-registration revision 36).

Source: WildChat-1M and WildChat-4.8M (Allen Institute for AI, ODC-BY), chats people had with ChatGPT through a public
page that stored them; a person is one hashed IP address. Chosen by reading, before any system read them
(docs/specs/FINAL_PREREGISTRATION.md revision 36). Public data; the built files stay under logs/.

Rules, the same for all six, fixed before building:
- every language, the dataset's own non-toxic conversations only, in date order;
- WildChat keeps a conversation again each time it grows, and edited branches: the part a conversation shares with an
  earlier one of the same person is taken once, the rest is kept (repeated short messages inside a conversation stay);
- a pair is a user message and the reply right after it, both with text; a pair with a message over 60,000 characters
  (a pasted file) is left out; when a message of five words or more is sent again word for word within the session (a
  new try at the reply), only the last try is kept;
- a conversation with a long message about the person's own resume, CV or cover letter is left out, and so is any single
  pair that mentions one (personal detail that is not the project);
- e-mail addresses, international phone numbers, access keys and the person's own name where they typed it are replaced by
  [EMAIL], [PHONE], [KEY] and [NAME] (the name patterns stay in logs/real-people/names.json, never in the repository);
  nothing else is edited;
- a turn's time is its reply's own timestamp (else the conversation's), moved on by a second where two are equal;
- a history over 900,000 tokens is cut at the end of the last session (no gap of six hours) that keeps it at or under
  900,000; when that leaves under 700,000, the cut falls inside the next session, at 800,000.

    uv run --no-sync --with duckdb python experiments/real_people/build.py            # build all, write the manifest
    uv run --no-sync --with duckdb python experiments/real_people/build.py --check    # rebuild and compare with the manifest
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "logs/final-real"
MANIFEST = Path(__file__).with_name("MANIFEST.json")
SOURCES = {"1M": ROOT / "logs/real-people/wildchat", "4.8M": ROOT / "logs/real-people/wildchat48/data"}
PROVENANCE = "wildchat_message_time"
# key -> (hashed IP prefix, what the person is doing)
PEOPLE = {
    "STORY": ("322e402a1e", "invents a story universe and a strategy game, over 67 days"),
    "NOVEL": ("cc95192997", "writes a science-fiction novel"),
    "VIDEO": ("fc43389069", "builds a tool that turns stories into videos"),
    "CIRCUIT": ("0f7606d3c2", "designs circuits with reinforcement learning and graph networks"),
    "STUDENT": ("9c4e0eb8cc", "a student: thesis, computer build, job applications, videos"),
    "DEMAND": ("59cc4f7671", "forecasts demand for a company"),
}
MAX_TOKENS, MIN_TOKENS, MID_TOKENS = 900_000, 700_000, 800_000
RESUME = re.compile(r"\bCV\b|\b[Cc]urriculum [Vv]itae\b|\b[Cc]over [Ll]etter\b|\b[Rr]ésumé|\b(?:[Mm]y|[Aa]|[Rr]evised|[Uu]pdated|[Yy]our) [Rr]esume\b|\bpre-employment\b")
PHONE = re.compile(r"(?<![\w.])\+\d{1,3}[ \-]?\(?\d{2,4}\)?[ \-]?\d{3,4}[ \-]?\d{3,5}(?!\d)")
NAMES = ROOT / "logs/real-people/names.json"
RESUME_WORDS = 80
MAX_CHARS = 60_000
RETRY_WORDS, RETRY_GAP = 5, timedelta(hours=6)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}(?:\.[A-Za-z]{2,})*")
KEY = re.compile(r"(sk-[A-Za-z0-9_\-]{20,}|gsk_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}"
                 r"|AIza[0-9A-Za-z_\-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----)", re.S)
NAMED_KEY = re.compile(r"((?:api[_-]?key|secret|token|passwd|password)[\"']?\s*[=:]\s*[\"'])([^\"'\s]{16,})([\"'])", re.I)


def clean(text, names=()):
    text, keys = KEY.subn("[KEY]", text or "")
    text, named = NAMED_KEY.subn(r"\1[KEY]\3", text)
    for name in names:
        text = re.sub(name, "[NAME]", text)
    text = PHONE.sub("[PHONE]", text)
    text, mails = EMAIL.subn("[EMAIL]", text)
    return text.replace("\x00", ""), keys + named, mails


def stamp(value):
    if value is None:
        return None
    t = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)


def conversations(prefix):
    """Every non-toxic conversation of one person, from both releases, one row per conversation hash, in date order."""
    import duckdb
    con, rows = duckdb.connect(), {}
    for name, folder in SOURCES.items():
        files = sorted(str(f) for f in folder.glob("train-*.parquet"))
        if not files:
            raise FileNotFoundError(folder)
        for h, ts, toxic, conv in con.execute(
                f"SELECT conversation_hash, timestamp, toxic, conversation FROM read_parquet({files!r}) WHERE hashed_ip LIKE ?",
                [prefix + "%"]).fetchall():
            if not toxic and h not in rows:
                rows[h] = (stamp(ts), conv, name)
    return sorted(((ts, h, conv, name) for h, (ts, conv, name) in rows.items()), key=lambda r: (r[0], len(r[2]), r[1]))


def pairs(chats, names=()):
    """Pairs in order, each once; what was left out and why."""
    seen_prefixes, out = set(), []
    count = dict(conversations=len(chats), resume=0, resume_pairs=0, shared_messages=0, unpaired=0, pasted_file=0, retried=0, keys=0, emails=0)
    for ts, h, conv, source in chats:
        messages = [(m["role"], m["content"] or "", m.get("timestamp")) for m in conv]
        if any(r == "user" and RESUME.search(t) and len(t.split()) >= RESUME_WORDS for r, t, _ in messages):
            count["resume"] += 1
            continue
        digest, shared = hashlib.sha256(), 0
        ids = []
        for r, t, _ in messages:
            digest.update(f"{r}\x1f{t}\x1e".encode())
            ids.append(digest.hexdigest())
        while shared < len(ids) and ids[shared] in seen_prefixes:
            shared += 1
        seen_prefixes.update(ids)
        count["shared_messages"] += shared
        i = shared if shared % 2 == 0 else shared - 1 if shared < len(ids) else len(ids)
        while i < len(messages) - 1:
            (r1, u, _), (r2, a, at) = messages[i], messages[i + 1]
            if r1 == "user" and r2 == "assistant" and u.strip() and a.strip():
                if RESUME.search(u):
                    count["resume_pairs"] += 1
                    i += 2
                    continue
                if max(len(u), len(a)) > MAX_CHARS:
                    count["pasted_file"] += 1
                    i += 2
                    continue
                (u, k1, m1), (a, k2, m2) = clean(u, names), clean(a, names)
                count["keys"] += k1 + k2
                count["emails"] += m1 + m2
                out.append(dict(prompt=u, response=a, at=stamp(at) or ts, conversation=h, source=source))
                i += 2
            else:
                count["unpaired"] += 1
                i += 1
    out.sort(key=lambda p: p["at"])                      # stable: pairs of one conversation stay in order
    kept, later = [], {}
    for p in reversed(out):
        again = later.get(p["prompt"])
        if len(p["prompt"].split()) >= RETRY_WORDS and again is not None and again - p["at"] <= RETRY_GAP:
            count["retried"] += 1
        else:
            kept.append(p)
        later[p["prompt"]] = p["at"]
    out = kept[::-1]
    last = None
    for p in out:
        if last is not None and p["at"] <= last:
            p["at"] = last + timedelta(seconds=1)
        last = p["at"]
    return out, count


def cut(rows, tokens):
    """How many pairs are kept."""
    total = sum(tokens)
    if total <= MAX_TOKENS:
        return len(rows), "whole"
    from experiments.z2.clock import source_sessions
    running, at, best = 0, 0, 0
    for s in source_sessions([r["at"] for r in rows]):
        running += sum(tokens[at:s["last_turn"]])
        at = s["last_turn"]
        if running > MAX_TOKENS:
            break
        best = at
    if sum(tokens[:best]) >= MIN_TOKENS:
        return best, "session end"
    running = 0
    for i, t in enumerate(tokens):
        running += t
        if running >= MID_TOKENS:
            return i + 1, "inside a session"
    raise AssertionError("unreachable")


def build(key):
    from experiments.v3_repair.prepare_inputs import digest
    from experiments.z2.clock import source_sessions
    from src.memory import tokens as T
    prefix, what = PEOPLE[key]
    names = json.loads(NAMES.read_text()).get(key, []) if NAMES.exists() else []
    if key == "STUDENT" and not names:
        raise SystemExit(f"{NAMES} is missing: the student's name would stay in the text")
    rows, count = pairs(conversations(prefix), names)
    sizes = [T.count(r["prompt"]) + T.count(r["response"]) for r in rows]
    n, how = cut(rows, sizes)
    out = []
    for r in rows[:n]:
        row = dict(prompt=r["prompt"], response=r["response"], timestamp=r["at"].isoformat(), conversation_id=f"real-{key.lower()}")
        out.append(dict(row, turn_number=len(out) + 1, corpus_line=None, original_pair_sha256=digest(row),
                        timestamp_provenance=PROVENANCE, wildchat_conversation=r["conversation"]))
    text = json.dumps(out, ensure_ascii=False) + "\n"
    sessions = source_sessions([r["at"] for r in rows[:n]])
    return text, dict(hashed_ip_prefix=prefix, what=what, pairs=n, pairs_before_cut=len(rows), cut=how, tokens=sum(sizes[:n]),
                      tokens_before_cut=sum(sizes), sessions=len(sessions), days=len({r["at"].date() for r in rows[:n]}),
                      first=out[0]["timestamp"], last=out[-1]["timestamp"], conversations_used=len({r["conversation"] for r in rows[:n]}),
                      left_out=count, sha256=hashlib.sha256(text.encode()).hexdigest())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="rebuild and compare with the manifest; write nothing")
    args = parser.parse_args()
    manifest = {}
    for key in PEOPLE:
        text, info = build(key)
        manifest[key] = info
        print(key, json.dumps({k: v for k, v in info.items() if k not in ("what", "sha256")}))
        path = OUT / key / "originals.json"
        if args.check:
            if json.loads(MANIFEST.read_text())["histories"][key]["sha256"] != info["sha256"]:
                raise SystemExit(f"{key}: the rebuilt history differs from the manifest")
            continue
        if path.exists() and path.read_text() != text:
            raise SystemExit(f"{path} exists with other content; move it aside first")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if not args.check:
        MANIFEST.write_text(json.dumps(dict(sources={k: v.name for k, v in SOURCES.items()}, datasets=["allenai/WildChat-1M", "allenai/WildChat-4.8M"],
                                            licence="ODC-BY", histories=manifest), indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
