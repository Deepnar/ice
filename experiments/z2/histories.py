"""Every history Z2 (and later FINAL) runs, in one place.

Z2 D13: anything Z2 hard-codes to B/C is a parameter. A new history is an entry here,
not an edit across the tools. One history is one conversation replayed into one store;
a multi-chat group (FINAL candidates, Z3 D1) needs multi-conversation replay first.
"""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OFFLINE = "logs/v3-offline-input-plan-2026-10-10-r4"


@dataclass(frozen=True)
class History:
    key: str
    slug: str                      # the conversation replayed (seed_v3 id)
    originals: str                 # role-separated originals in turn order (repo-relative)
    turns: int
    import_rows: bool              # replay rows come from `originals`, not seed_v3's corpus
    target_occurrences: int        # question occurrences before the Z2/FINAL split
    asks_per_family: float         # first ask + repeats, measured per history
    planned_asks: int              # the meter's planning number until the asks exist
    ledger: str = ""
    changes: str = ""
    asks: str = ""

    def path(self, field: str) -> Path:
        return ROOT / getattr(self, field)


HISTORIES = {
    "B": History("B", "bb558b5f", f"{OFFLINE}/final-originals-B.json", 1119, False, 500, 2.3, 345,
                 ledger="logs/z2-ledger-detail-2026-10-18-r2/B/ledger.json",
                 changes="logs/z2-questions-final/B/changes.json",
                 asks="logs/z2-questions-final/B/z2-asks.json"),
    # C's short history (325 turns, 13 checkpoints) gave 110 asks from 73 families = 1.5
    # (2026-10-19); B keeps the planned 2.3.
    "C": History("C", "a77c15cf", f"{OFFLINE}/final-originals-C.json", 325, True, 200, 1.5, 133,
                 ledger="logs/z2-ledger-detail-2026-10-18-r2/C/ledger.json",
                 changes="logs/z2-questions-final/C/changes.json",
                 asks="logs/z2-questions-final/C/z2-asks.json"),
}

# FINAL private histories (FINAL_experiments.md §2.1, 2026-10-26). Originals from
# experiments/final/private_originals.py; ledger, changes and asks are produced by Z2's
# S1-S6 chain into logs/final-questions/<key>/ (all of each history's families are FINAL's:
# no 60/40 split). Targets follow B's ~0.45 occurrences per pair; short histories ask
# 1.5 times per family, as C did.
FINAL_INPUTS = "logs/final-private-inputs"
FINAL_PRIVATE = {
    key: History(key, prefix, f"{FINAL_INPUTS}/final-originals-{key}.json", pairs, True,
                 round(pairs * 0.45), 1.5, round(pairs * 0.45 / 1.5),
                 ledger=f"logs/final-questions/{key}/ledger.json",
                 changes=f"logs/final-questions/{key}/changes.json",
                 asks=f"logs/final-questions/{key}/asks.json")
    # D (v2 Dataset D, 251 pairs) was dropped from FINAL 2026-10-28: v3's hyper-parameters were tuned on it.
    # ICE2 (added 2026-10-31, pre-registration revision 4): the chat that continues C's project, from
    # the later DeepSeek export — C's kind of history (technical, paste-heavy) without repeating C.
    for key, prefix, pairs in (("A", "633e26f8", 290), ("SW", "bd94e64b", 128),
                               ("LAP", "942699a4", 101), ("ICE2", "cb1ff23b", 331))
}
HISTORIES.update(FINAL_PRIVATE)


# FINAL synthetic histories S1-S9 (source clock): originals written by
# experiments/synth/generate.py into logs/final-synth/<id>/ (a turn that never verifies stops the
# conversation for repair, so every kept turn is verified), asks checked and committed beside the
# plans (experiments/synth/plans/<id>.asks.json).
def _synthetic():
    from experiments.synth.plans import BRIEFS
    # S1–S8 read the plan's asks plus their no-memory controls (FINAL revision 5; written once the
    # conversation exists, experiments/final/no_memory_controls.py); S9 keeps its gate questions
    return {sid: History(sid, f"syn{sid.lower()}", f"logs/final-synth/{sid}/originals.json", brief["pairs"], True,
                         0, 1.0, 0, asks=(f"experiments/synth/plans/{sid}.asks.json" if sid == "S9"
                                          else f"logs/final-synth/{sid}/asks.json"))
            for sid, brief in BRIEFS.items()}


# FINAL BEAM histories (source clock): the 40 MANIFEST conversations, exported by
# experiments/beam/adapter.py into logs/final-beam/<tier>/<id>/; keys BEAM-<tier>-<id>.
def _beam():
    import json
    manifest = ROOT / "experiments/beam/MANIFEST.json"
    if not manifest.exists():
        return {}
    out = {}
    for tier, t in json.loads(manifest.read_text())["tiers"].items():
        for c in t["conversations"]:
            key = f"BEAM-{tier}-{c['conversation_id']}"
            d = f"logs/final-beam/{tier}/{c['conversation_id']}"
            out[key] = History(key, f"beam{tier.lower()}{c['conversation_id']}", f"{d}/originals.json",
                               c["user_messages"], True, 0, 1.0, 20, asks=f"{d}/asks.json")
    return out


# FINAL LoCoMo histories (source clock; pre-registration r2 §4, an extra table): the 10
# conversations, exported by experiments/locomo/adapter.py into logs/final-locomo/<id>/.
def _locomo():
    import json
    manifest = ROOT / "experiments/locomo/MANIFEST.json"
    if not manifest.exists():
        return {}
    out = {}
    for sid, c in json.loads(manifest.read_text())["conversations"].items():
        key, d = f"LOCOMO-{sid}", f"logs/final-locomo/{sid}"
        out[key] = History(key, f"locomo{sid.replace('-', '')}", f"{d}/originals.json", c["turns"], True,
                           0, 1.0, c["questions"] + 10, asks=f"{d}/asks.json")     # + its no-memory controls
    return out


# Six other real people (pre-registration revision 36): WildChat, built by experiments/real_people/build.py into
# logs/final-real/<key>/ (source clock: each turn's own date). Their ledger, changes and asks come from the private chain.
def _real():
    import json
    manifest = ROOT / "experiments/real_people/MANIFEST.json"
    if not manifest.exists():
        return {}
    d = "logs/final-questions"
    # 143 occurrences / 1.5 = 95 families planned, so ~70 memory questions survive review (A kept 64 of 87; counts
    # amended by the maintainer 2026-12-07, before any question: was 60 = 40 families)
    return {k: History(k, f"real{k.lower()}", f"logs/final-real/{k}/originals.json", h["pairs"], True, 143, 1.5, 143,
                       ledger=f"{d}/{k}/ledger.json", changes=f"{d}/{k}/changes.json", asks=f"{d}/{k}/asks.json")
            for k, h in json.loads(manifest.read_text())["histories"].items()}


SYNTHETIC = _synthetic()
REAL = _real()
BEAM = _beam()
LOCOMO = _locomo()
HISTORIES.update(SYNTHETIC)
HISTORIES.update(BEAM)
HISTORIES.update(LOCOMO)
HISTORIES.update(REAL)
