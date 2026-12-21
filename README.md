<div align="center">

# ICE — Infinite Context Engine

**A local-first memory layer for conversational AI, and the test bench used to study what such a memory needs.**
</div>

ICE sits between a chat client and any OpenAI-compatible model and gives the model a memory of
everything it has discussed, on your own hardware.

### ICE: what happens to one message

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420, "nodeSpacing": 30, "rankSpacing": 32}}}%%
flowchart TB
    C["Chat client"] --> K(["Is memory needed? (a small classifier)"])
    K -- yes --> S["Keywords · meaning · facts · archive, searched in parallel"]
    S --> F["Fused, reranked, packed into a token budget, each piece dated"]
    F --> M["Your model answers (Ollama or vLLM); the answer streams back"]
    K -- no --> M
    M -. after the answer .-> B["Exchange stored verbatim; facts written, quoted and checked"]
    B --> DB[("PostgreSQL + pgvector")]
    DB -.-> S
```

### LSREP: how a memory is tested

LSREP, the test both papers use, replays a conversation through any memory and asks each question again as the
history grows.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420, "nodeSpacing": 30, "rankSpacing": 32}}}%%
flowchart TB
    H["A long history: synthetic from a plan, or a real person's chats"] --> R["Replayed turn by turn into the memory under test"]
    R --> CP["Checkpoint: the store is frozen and the questions due here are asked, each again at 25 · 50 · 75 · 100% of the history"]
    CP --> SEL["The memory fills the prompt; a model answers"]
    SEL --> J["Judged against the key valid at this checkpoint<br/>(keys change when a fact does)"]
    SEL -. no model, no judge .-> E["Evidence found:<br/>did the cited turns<br/>reach the prompt?"]
```

## Papers

### Rashomon Recall: What Makes a Memory System Win, Architecture or Benchmark? (2026, ICE v3)

The same memory, unchanged, wins on one benchmark and loses on another. With a 2,000-token memory,
plain vector search with dates is 11.1 points ahead of ICE on LongMemEval, and ICE is 17.4 points ahead on six
people's real chat histories; counted with no answering model and no judge, the sign flips the same
way. The sign is set mostly by **whose words a question asks about**: a search over single messages
finds the user's short question and not the assistant's long reply. Across 19 histories, three public
benchmarks and five memories, in a pre-registered study, one part carries ICE's lead on long real
chats (a reranker), and nothing ICE adds beyond two searches and that reranker was shown to change accuracy.

| Test | Questions | ICE | Vector search | ICE − vector [95% CI] |
|---|--:|--:|--:|--:|
| LongMemEval-S ¹ | 100 | 84.0 | **90.0** | −6.0 [−13.0, +1.0] |
| LoCoMo (J), 2K memory ¹ | 1,540 | **77.7** | 71.9 | +5.8 [+4.2, +7.3] |
| BEAM, 100K tokens ² | 400 | 0.744 | **0.776** | −0.032 [−0.048, −0.015] |
| LSREP, synthetic histories | 2,397 | 90.1 | **91.9** | −1.8 [−2.9, −0.7] |
| LSREP, the author's histories | 752 | **61.8** | 49.8 | +11.9 [+6.2, +17.5] |
| LSREP, six people's histories (public) | 1,390 | **61.1** | 50.7 | +10.2 [+5.9, +14.2] |

<sub>Accuracy (% fully correct) from the paper's Table 1, the same two memories on every test; vector search has dates
except on BEAM. LSREP rows: Muse Spark 1.2 answers, Muse Spark 1.3 judges, every question at every point it was
asked. ¹ GPT-4o-mini answers; LongMemEval's official judge, Mem0's J for LoCoMo. ² BEAM's own 0–1 score. Intervals:
bootstrap over question families.</sub>

**LSREP needs no judge to see the flip.** Counting only whether the turns an answer needs reached the prompt (2K
memory, no answering model): vector search is 25.1 points ahead on LongMemEval, ICE 26.9 points ahead on the six people.

- **Paper:** arXiv link to follow; [PDF and the v3 classifier](https://github.com/Deepnar/ice/releases/tag/rashomon-v1) in release `rashomon-v1`
- **Evaluated system:** git tag `v3-z3-freeze`
- **Every number in the paper:** [`ALL_RESULTS.md`](experiments/final/results/ALL_RESULTS.md), generated from the run files
- **On Hugging Face** ([collection](https://huggingface.co/collections/Deepnar/rashomon-recall-ice-v3-6b294cbd63ed64dff03b193d)):
  the test's histories, questions and keys ([`lsrep`](https://huggingface.co/datasets/Deepnar/lsrep)), every saved
  prompt, answer and grade ([`rashomon-recall-runs`](https://huggingface.co/datasets/Deepnar/rashomon-recall-runs)),
  and the v3 classifier ([`ice-v3-classifier`](https://huggingface.co/Deepnar/ice-v3-classifier))
- **Pre-registration and its dated revisions:** [`FINAL_PREREGISTRATION.md`](docs/specs/FINAL_PREREGISTRATION.md)
- **Paper source:** [`experiments/paper_single/`](experiments/paper_single/); every number is typeset from the results file

### LSREP: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory (2026, ICE v2)

Introduces LSREP: replay a conversation through a memory and ask each question again as the history
grows, against keys that change when a fact does. Evaluates the earlier ICE v2.

- **Paper:** [arXiv:2609.16730](https://arxiv.org/abs/2609.16730) · [PDF copy](experiments/paper/ICE_paper_v2.pdf)
- **Evaluated system:** git tag `v2-paper-eval`
- **Checks:** [fidelity audit](experiments/paper/notes/FIDELITY_AUDIT.md) · [artifacts](experiments/paper/ARTIFACTS.md) ·
  [v2 models](https://huggingface.co/collections/Deepnar/ice-lsrep-reproducibility-6ac6210257541dd6f8594e14)

The two papers describe different versions; their numbers are not comparable.

## How it works

Each message passes through a fast path before the answer and a background path after it.

- **Before the answer.** A small classifier head over a frozen `Qwen3-Embedding-0.6B` encoder decides
  whether memory is needed. Keyword search (BM25), meaning search, a search over stored facts and an
  archive search run in parallel; their lists are fused (RRF), reranked by `Qwen3-Reranker-0.6B`, and
  packed into a token budget, each piece dated.
- **After the answer.** The exchange is stored verbatim (message and reply together). A background
  model writes facts, each grounded in a quote and checked by an NLI model, with a validity interval so
  a replaced fact stays as history. Scheduled jobs fade, group and tidy the stores.
- **Also:** conversation import (ChatGPT, Claude, DeepSeek exports), an MCP server (`ice-mcp`), and
  user control (`/remember`, `/forget`, scoping, an incognito mode, real deletion).

Every part has a switch, which is how the papers take it apart.
[`docs/ICE_Architecture.md`](docs/ICE_Architecture.md) describes the system as built.

## Running ICE

> [!IMPORTANT]
> ICE is a research system built on one Linux workstation with an NVIDIA GPU. It is not packaged
> software; expect to adapt the set-up.

Needs Linux, Docker, [uv](https://docs.astral.sh/uv/), Python 3.11, and a running
[Ollama](https://ollama.com) with at least one model.

```bash
docker compose -f docker/docker-compose.yml up -d    # PostgreSQL + pgvector
uv sync
uv run alembic upgrade head
uv run uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

Settings come from `.env` (every field and default: `src/api/config.py`). Point an OpenAI-compatible
client at `http://localhost:8000/v1`, model `ice-proxy`; an `X-ICE-Conversation-ID` header scopes
memory to a conversation. Fast checks: `uv run pytest tests/smoke -q -m quick`.

## Repository layout

```
src/            the proxy, classifier, retrieval, memory stores, background jobs, MCP server
experiments/    LSREP, benchmark adapters, results and the papers
docs/           architecture, roadmap, provenance, pre-registrations
tests/          integration scripts and a pytest smoke suite
```

## Status

A research project by one author, not a product. The author's own conversation histories used in both
papers are not public; the protocol, harness, synthetic histories and results are. The six public
histories are rebuilt from WildChat by
[`experiments/real_people/build.py`](experiments/real_people/build.py). Planned work:
[`docs/ROADMAP.md`](docs/ROADMAP.md).

## Citation

```bibtex
@misc{sonar2026rashomon,
  author = {Sonar, Deepesh},
  title  = {Rashomon Recall: What Makes a Memory System Win, Architecture or Benchmark?},
  year   = {2026},
  url    = {https://github.com/Deepnar/ice}
}

@misc{sonar2026lsrep,
  author        = {Sonar, Deepesh},
  title         = {{LSREP}: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory, with {ICE v2} as an Audited Local-First Architecture},
  year          = {2026},
  eprint        = {2609.16730},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2609.16730}
}

@software{sonar2026ice,
  author = {Sonar, Deepesh},
  title  = {{ICE}: Infinite Context Engine},
  year   = {2026},
  doi    = {10.5281/zenodo.21759702},
  url    = {https://doi.org/10.5281/zenodo.21759702}
}
```

## License

[Apache License 2.0](LICENSE); attribution in [`NOTICE`](NOTICE).
