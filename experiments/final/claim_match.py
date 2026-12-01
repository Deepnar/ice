"""Can a mechanical check replace the judge's claim check? Tested on the maintainer's claim labels.

The claim check (grade.check_claims) calls stated claims "confirmed invented" (Part D2 of ALL_RESULTS:
94 of 105 decidable flags are stated). Each rule below withdraws a flag mechanically, no model call to
the cloud; it is scored on the flags the maintainer labelled (human_sample.py) — how many STATED claims it
clears (wanted) and how many truly invented ones it clears (harm). Exploratory: rules and thresholds
were chosen after seeing these labels (only 11 real inventions), so no threshold here is validated.

  details     sca_recheck's rule: every quoted value, multi-word proper name and number in the text
  entities    GLiNER (urchade/gliner_large-v2.1) entities of the claim, all found in the text
  2-grams     share of the claim's word pairs found in the text (citations in [] dropped)
  NLI         DeBERTa-v3-large MNLI entailment of the claim by its 6 nearest passages (max)

The text is the conversation up to the question's checkpoint. Models load from the local Hugging Face
cache only (no download); GPU when present.

    uv run --no-sync python experiments/final/claim_match.py
writes logs/final-run-main/human-sample/claim-match.json (read by all_results.py, Part D2)
"""
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

HUMAN = ROOT / "logs/final-run-main/human-sample"
GLINER = "urchade/gliner_large-v2.1"
NLI = "MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli"
LABELS = ["person", "organization", "location", "date", "time", "number", "quantity", "money", "product",
          "event", "title", "software"]
WORD = re.compile(r"[a-z0-9]+")
STOP = set("the a an and or of to in on at for with is was are were be been it its that this you your i my me we "
           "our he she they his her their as by from but not no so if then than there here what which who when "
           "where how do did done has have had".split())


def local_snapshot(repo):
    """The cached snapshot folder of a Hugging Face model (offline; this cache has no refs/main)."""
    from huggingface_hub.constants import HF_HUB_CACHE
    found = sorted(Path(HF_HUB_CACHE).glob(f"models--{repo.replace('/', '--')}/snapshots/*/config.json"))
    if not found:
        raise SystemExit(f"{repo} is not in the local Hugging Face cache")
    return str(found[-1].parent)


def pairs(text):
    w = WORD.findall(text.lower())
    return {" ".join(w[i:i + 2]) for i in range(len(w) - 1) if not (w[i] in STOP and w[i + 1] in STOP)}


def flags():
    """Every 'confirmed invented' flag the maintainer labelled stated / not stated, with its text."""
    from experiments.final.all_results import human_check
    from experiments.final.human_sample import nearest, passages
    from experiments.final.sca_recheck import Conversation, details
    from experiments.z2.ledger import load_history
    key, items, verdicts = human_check()
    convs, out = {}, []
    for i, k in key.items():
        h = k["history"]
        cp = int(re.search(r"@(\d+)#", k["key"]).group(1))
        for n, v in enumerate(k["claim_verdicts"]):
            label = ((verdicts.get(i) or {}).get("claims") or {}).get(str(n))
            if v != "confirmed_invented" or label not in ("stated", "not_stated"):
                continue
            if h not in convs:
                convs[h] = (Conversation(h), load_history(h))
            conv, originals = convs[h]
            raw = conv.upto(cp)
            claim = re.sub(r"\[[^\]]*\]", "", items[i]["claims"][n]["text"])
            d = details(items[i]["claims"][n]["text"])
            out.append(dict(item=i, label=label, claim=claim, raw=raw, words=" ".join(WORD.findall(raw)),
                            details_ok=bool(d) and all(x in raw for x in d), has_details=bool(d),
                            top=[c[2] for c in nearest(claim, passages(originals, cp))]))
    return out


def score(rows, name, rule):
    return dict(rule=name, stated_cleared=sum(1 for r in rows if r["label"] == "stated" and rule(r)),
                invented_cleared=sum(1 for r in rows if r["label"] == "not_stated" and rule(r)))


def main():
    import torch
    from gliner import GLiNER
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    device = "cuda" if torch.cuda.is_available() else "cpu"
    rows = flags()
    ner = GLiNER.from_pretrained(GLINER).to(device)
    path = local_snapshot(NLI)
    tok, nli = AutoTokenizer.from_pretrained(path), AutoModelForSequenceClassification.from_pretrained(path).to(device).eval()
    entail = next(i for i, l in nli.config.id2label.items() if l.lower().startswith("entail"))
    for r in rows:
        g = pairs(r["claim"])
        r["pair_share"] = sum(x in r["words"] for x in g) / len(g) if g else 0.0
        ents = [e["text"] for e in ner.predict_entities(r["claim"], LABELS, threshold=0.5)]
        r["entities"] = len(ents)
        r["entities_ok"] = all(" ".join(WORD.findall(e.lower())) in r["words"] for e in ents)
        with torch.no_grad():
            x = tok(r["top"], [r["claim"]] * len(r["top"]), truncation="only_first", max_length=512, padding=True,
                    return_tensors="pt").to(device)
            r["entailment"] = float(torch.softmax(nli(**x).logits, -1)[:, entail].max())
    rules = [score(rows, "current recheck (names, numbers, quoted values present)", lambda r: r["details_ok"]),
             score(rows, "GLiNER entities all present", lambda r: r["entities"] and r["entities_ok"])]
    for t in (0.5, 0.6, 0.7):
        rules += [score(rows, f"word pairs ≥ {t:.0%}", lambda r, t=t: r["pair_share"] >= t),
                  score(rows, f"word pairs ≥ {t:.0%} and no entity missing",
                        lambda r, t=t: r["pair_share"] >= t and r["entities_ok"])]
    for t in (0.5, 0.7, 0.9):
        rules += [score(rows, f"NLI entailment ≥ {t}", lambda r, t=t: r["entailment"] >= t),
                  score(rows, f"NLI entailment ≥ {t} and no entity missing",
                        lambda r, t=t: r["entailment"] >= t and r["entities_ok"])]
    res = dict(flags=len(rows), stated=sum(r["label"] == "stated" for r in rows),
               invented=sum(r["label"] == "not_stated" for r in rows), models=dict(ner=GLINER, nli=NLI), rules=rules)
    (HUMAN / "claim-match.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
