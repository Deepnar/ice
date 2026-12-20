"""How much of the private test histories the classifier head was trained on, and what that changes (2026-12-03;
no model call; pre-registration revision 32, exploratory).

ICE's classifier (models/classifier/ice_classifier_v4_schema2.pt) was trained on prompts that include the private
test histories' own user turns (its labels are topic, intent and context tags — never answers). This counts the
overlap, retrains the head with the training recipe unchanged but without every row of the test conversations, and
compares its decisions with the shipped head's on the private questions and turns; the same recipe on every row with
two seeds gives the retraining noise. The gate is replayed from FINAL's saved decision record: only the classifier's
need-for-memory probability is swapped. Reading the memory again with the retrained head is not done here.

    uv run --no-sync python experiments/final/classifier_overlap.py     # GPU for a few minutes
writes logs/final-run-main/classifier-overlap.json (counts only; no text)

    ... classifier_overlap.py --save-heads DIR    (classifier_reread.py, 2026-12-20)
also saves the retrained heads as loadable checkpoints (DIR/head-<name>.pt: the shipped checkpoint with its weights swapped) and
writes its counts to DIR/classifier-overlap.json, never over the file the papers quote.
"""
import argparse
import collections
import glob
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FINAL = ROOT / "logs/final-run-main"
DATA = ROOT / "data/labeled/v2"
PRIVATE = ("A", "SW", "LAP", "ICE2", "B")
OWN = ("personal", "icedev")
MIN_CHARS, MIN_TURNS = 25, 5          # a shorter turn ("ok", "continue") matches by chance; a test conversation matches often
QUESTIONS = {"B": "logs/z2-questions-final"}

norm = lambda t: re.sub(r"\W+", " ", (t or "").lower()).strip()


def rows_of(split):
    return [json.loads(line) for line in (DATA / f"{split}.jsonl").open()]


def retrain(torch, schema, splits, drop, seed):
    """pipeline/train.py's recipe (AdamW 1e-3, batch 512, capped pos-weights, early stop on validation loss)."""
    from src.classifier.model import ICEClassifier, compute_pos_weights, head_losses
    torch.manual_seed(seed)
    data = {}
    for k, (emb, lab, rows) in splits.items():
        keep = torch.tensor([not (drop and drop(r)) for r in rows], device=emb.device)
        data[k] = (emb[keep], lab[keep])
    (x, y), (xv, yv) = data["train"], data["val"]
    weights = compute_pos_weights(y, schema, cap=5)
    model = ICEClassifier(schema=schema, input_dim=x.shape[1], trunk_dims=(512, 256))
    model.fit_input_stats(x.cpu())
    model.to(x.device)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
    best, state, since = float("inf"), None, 0
    for _ in range(200):
        model.train()
        perm = torch.randperm(len(x), device=x.device)
        for i in range(0, len(x), 512):
            j = perm[i:i + 512]
            opt.zero_grad()
            sum(head_losses(model.forward_heads(x[j]), y[j], schema, weights).values()).backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            loss = float(sum(head_losses(model.forward_heads(xv), yv, schema, weights).values()))
        if loss < best - 1e-4:
            best, since, state = loss, 0, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            since += 1
        if since >= 15:
            break
    return state, len(x)


def main():
    import torch
    ap = argparse.ArgumentParser()
    ap.add_argument("--save-heads", type=Path, help="also save the retrained heads here, and write the counts here")
    args = ap.parse_args()
    from sentence_transformers import SentenceTransformer

    from experiments.z2.ledger import load_history
    from src.api.config import settings
    from src.classifier import templates
    from src.classifier.dataset import _row_labels
    from src.classifier.model import ICEClassifier
    from src.classifier.schema import load_schema

    schema, dev = load_schema(), "cuda" if torch.cuda.is_available() else "cpu"
    rows = {k: rows_of(k) for k in ("train", "val")}
    histories = {h: load_history(h) for h in PRIVATE}

    # --- the overlap ---
    train_text = {norm(r["text"]) for r in rows["train"] if len(norm(r["text"])) > MIN_CHARS}
    overlap, questions_in = {}, [0, 0]
    for h, hist in histories.items():
        turns = [t for t in (norm(x.get("prompt")) for x in hist) if len(t) > MIN_CHARS]
        overlap[h] = dict(turns=len(turns), in_training=sum(t in train_text for t in turns))
        occ = json.loads((ROOT / QUESTIONS.get(h, "logs/final-questions") / h / "occurrences.json").read_text())
        questions_in[0] += sum(norm(o["question"]) in train_text for o in occ)
        questions_in[1] += len(occ)
    test_turns = {norm(x.get("prompt")) for hist in histories.values() for x in hist}
    matches = collections.Counter(r["conversation_id"] for k in rows for r in rows[k]
                                  if norm(r["text"]) in test_turns and len(norm(r["text"])) > MIN_CHARS)
    test_conv = {c for c, n in matches.items() if c and n >= MIN_TURNS}
    drop = lambda r: r["source"] in OWN and (norm(r["text"]) in test_turns or r.get("conversation_id") in test_conv)

    # --- the heads ---
    splits = {}
    for k, rs in rows.items():
        emb = torch.load(glob.glob(str(DATA / f"{k}.jsonl.emb_*.pt"))[0], map_location="cpu").float().to(dev)
        lab = torch.zeros((len(rs), schema.total_width))
        for i, r in enumerate(rs):
            for head in schema.heads:
                for t in _row_labels(r, head):
                    if head.has(t):
                        lab[i, head.index(t)] = 1.0
        if len(emb) != len(rs):
            raise SystemExit(f"{k}: cached embeddings do not match the rows")
        splits[k] = (emb, lab.to(dev), rs)
    shipped = torch.load(settings.classifier_model_path, map_location="cpu", weights_only=False)
    states = {"shipped": shipped["state_dict"]}
    kept = {}
    for name, d, seed in (("without", drop, 42), ("without_2", drop, 7), ("same", None, 42), ("same_2", None, 7)):
        states[name], kept[name] = retrain(torch, schema, splits, d, seed)
        print(name, kept[name], flush=True)
    for v in list(splits.values()):
        del v

    # --- the private questions as FINAL asked them, and the turns as they were written ---
    def context(past):
        turns = [templates.cap_turn(f"User: {x['prompt']}\nAssistant: {x['response']}") for x in past][-settings.classifier_context_turns:]
        return templates.truncate_context(turns, max_total_words=settings.classifier_context_max_words) if turns else None

    texts, meta = [], []
    for h, hist in histories.items():
        for f in sorted((FINAL / f"local-read-{h}/units/full_default").glob("*.json")):
            u = json.loads(f.read_text())
            if u["ask"].get("kind", "question") != "question":
                continue
            cp = int(u["ask"]["id"].split("@")[1].split("#")[0])
            texts.append(templates.render(u["ask"]["question"], context([x for x in hist if x["turn_number"] <= cp]),
                                          version=schema.template_version))
            meta.append(u["stage"])
    nq = len(texts)
    for hist in histories.values():
        texts += [templates.render(x["prompt"], context(hist[:i]), version=schema.template_version) for i, x in enumerate(hist)]
    encoder = SentenceTransformer(settings.embedding_model_name, device=dev)
    encoder.max_seq_length = 2048
    vectors = encoder.encode(texts, convert_to_tensor=True, batch_size=16, show_progress_bar=False).cpu().float()
    probs = {}
    for name, state in states.items():
        model = ICEClassifier(schema=schema, input_dim=1024, trunk_dims=(512, 256))
        model.load_state_dict(state)
        with torch.no_grad():
            probs[name] = torch.sigmoid(model.eval()(vectors))

    topic, intent, ctx = schema.heads
    threshold = shipped["tag_threshold"]

    def tags(p, head):
        block = p[head.offset:head.offset + len(head.labels)]
        return {head.labels[i] for i in range(len(head.labels)) if block[i] > threshold} or {head.labels[int(torch.argmax(block))]}

    memory = ctx.offset + list(ctx.labels).index("Needs_Memory")
    reproduced = sum(tags(probs["shipped"][i], topic) == set(meta[i]["topic_tags"]) for i in range(nq))
    drift = sum(abs(float(probs["shipped"][i][memory]) - meta[i]["gate"]["classifier_p_ltm"]) for i in range(nq)) / nq
    if reproduced < 0.97 * nq:
        raise SystemExit(f"the shipped head's saved tags were reproduced on only {reproduced} of {nq} questions")

    def retrieves(name, i):
        b = meta[i]["gate"]["b2_breakdown"]
        logit = lambda p: math.log(min(max(p, 1e-6), 1 - 1e-6) / (1 - min(max(p, 1e-6), 1 - 1e-6)))
        return b["logit"] - logit(b["p_ltm"]) + logit(float(probs[name][i][memory])) > 0

    def changed(a, b, idx):
        c = lambda fn: sum(fn(a, i) != fn(b, i) for i in idx)
        out = dict(n=len(idx), topic=c(lambda n, i: tags(probs[n][i], topic)), intent=c(lambda n, i: tags(probs[n][i], intent)),
                   creative=c(lambda n, i: "Creative_&_Media" in tags(probs[n][i], topic)))
        if idx[0] < nq:
            out["gate"] = c(retrieves)
        return out

    pairs = {"without the test conversations": [("shipped", "without"), ("shipped", "without_2")],
             "retraining noise": [("shipped", "same"), ("shipped", "same_2")]}
    result = dict(
        training_rows=len(rows["train"]), by_source=dict(collections.Counter(r["source"] for r in rows["train"])),
        overlap=overlap, questions_in_training=questions_in[0], questions=questions_in[1],
        test_conversations=len(test_conv), rows_dropped=sum(map(drop, rows["train"])), rows_kept=kept,
        saved_tags_reproduced=[reproduced, nq], mean_abs_p_difference=round(drift, 4),
        rule_says_retrieve=sum(m["gate"]["b2_retrieve"] for m in meta[:nq]),
        candidates=dict(mean=round(sum(sum(len(v) for v in m["generated_by_leg"].values()) for m in meta[:nq]) / nq), reranked=256),
        questions_changed={k: [changed(a, b, range(nq)) for a, b in v] for k, v in pairs.items()},
        turns_changed={k: [changed(a, b, range(nq, len(texts))) for a, b in v] for k, v in pairs.items()})
    out = FINAL
    if args.save_heads:
        out = args.save_heads if args.save_heads.is_absolute() else ROOT / args.save_heads
        out.mkdir(parents=True, exist_ok=True)
        for name in ("without", "same"):
            torch.save(dict(shipped, state_dict=states[name]), out / f"head-{name}.pt")
    (out / "classifier-overlap.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
