<div align="center">

<pre>
██╗ ██████╗███████╗    ██████╗ ███████╗███████╗███████╗ █████╗ ██████╗  ██████╗██╗  ██╗
██║██╔════╝██╔════╝    ██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗██╔══██╗██╔════╝██║  ██║
██║██║     █████╗      ██████╔╝█████╗  ███████╗█████╗  ███████║██████╔╝██║     ███████║
██║██║     ██╔══╝      ██╔══██╗██╔══╝  ╚════██║██╔══╝  ██╔══██║██╔══██╗██║     ██╔══██║
██║╚██████╗███████╗    ██║  ██║███████╗███████║███████╗██║  ██║██║  ██║╚██████╗██║  ██║
╚═╝ ╚═════╝╚══════╝    ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝
</pre>

### The research behind ICE and LSREP

**A local-first memory for conversational AI, the test that takes it apart, and every run behind both papers.**
</div>

| You want to | Go to |
|---|---|
| **test your own AI's memory** | [**LSREP**](https://github.com/Deepnar/lsrep): one command, any memory |
| **use ICE** as a memory for your own chats | its own repository, being built and not public yet |
| **read the papers, check a number, see an experiment** | you are here |

**ICE**, the Infinite Context Engine, sits between a chat client and any OpenAI-compatible model and gives the model a memory of
everything it has discussed, on your own hardware. The versions here are the ones the papers evaluated.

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
    H["A long chat history"] --> R["Replayed into the memory, turn by turn"]
    R --> CP["Checkpoint: the store is frozen"]
    CP --> Q["Questions asked, and asked again as the history grows"]
    Q --> A["The memory fills the prompt; a model answers"]
    A --> J["Graded against the key valid now"]
    A -. no judge .-> E["Did the needed turns reach the prompt?"]
    CP -. keep replaying .-> R
```

## Papers

### Rashomon Recall: What Makes a Memory System Win, Architecture or Benchmark? (2026, ICE v3)

Does a memory system win because of how it is built, or because of the benchmark it is tested on? We took one
memory apart (ICE, with a switch for every part) and one test apart (LSREP), and found the same memory, unchanged,
winning on real people's chat histories and losing on LongMemEval. What decides it is mostly **whose words a question
asks about**: the user's short message, or the assistant's long reply.

**Where ICE leads** (accuracy, % of answers fully correct):

| Test | ICE | Vector search | Long context | ICE − vector [95% CI] |
|---|--:|--:|--:|--:|
| Six people's real histories, both at a 2K memory ¹ | **49.5** | 31.8 | — | **+17.4** [+13.5, +21.4] |
| Six people's real histories ² | **61.1** | 50.7 | 44.9 | **+10.2** [+5.9, +14.2] |
| The author's own histories ² | **61.8** | 49.8 | 49.6 | **+11.9** [+6.2, +17.5] |
| LoCoMo (J), 2K memory ³ | **77.7** | 71.9 | — | **+5.8** [+4.2, +7.3] |

<sub>¹ Qwen4 35B A3B answers, GLM 5.3 Flash judges; 1,366 paired questions. ² LSREP, every question at every point it
was asked; Muse Spark 1.2 answers, Muse Spark 1.3 judges; 1,390 and 752 questions. ³ GPT-4o-mini answers, Mem0's J.
Vector search has dates. Intervals: bootstrap over question families.</sub>

**Measured with no model at all**, by whether the turns an answer needs reached the prompt (2K memory), ICE is
26.9 points ahead on the six people. Vector search leads on LongMemEval-S (90.0 to 84.0), on BEAM and on the synthetic
histories (by 1.8); every result, losses included, is in the paper's Table 1 and
[`ALL_RESULTS.md`](experiments/final/results/ALL_RESULTS.md).

- **Paper:** [arXiv:2612.34986](https://arxiv.org/abs/2612.34986); [PDF and the v3 classifier](https://github.com/Deepnar/ice-research/releases/tag/rashomon-v1) in release `rashomon-v1`
- **Evaluated system:** git tag `v3-z3-freeze`
- **Every number in the paper:** [`ALL_RESULTS.md`](experiments/final/results/ALL_RESULTS.md), generated from the run files
- **On Hugging Face** ([collection](https://huggingface.co/collections/Deepnar/rashomon-recall-ice-v3-6b294cbd63ed64dff03b193d)):
  the test's histories, questions and keys ([`lsrep`](https://huggingface.co/datasets/Deepnar/lsrep)), every saved
  prompt, answer and grade ([`rashomon-recall-runs`](https://huggingface.co/datasets/Deepnar/rashomon-recall-runs)),
  and the v3 classifier ([`ice-v3-classifier`](https://huggingface.co/Deepnar/ice-v3-classifier))
- **Pre-registration and its dated revisions:** [`FINAL_PREREGISTRATION.md`](docs/specs/FINAL_PREREGISTRATION.md)
- **Paper source:** [`experiments/paper_single/`](experiments/paper_single/); every number is typeset from the results file

### LSREP: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory (2026, ICE v2)

Introduces both: **LSREP**, which replays a conversation through a memory and asks each question again as the
history grows, against keys that change when a fact does; and **ICE** (v2), the local-first memory it audits.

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

## Running the evaluated ICE from source

> [!NOTE]
> To use ICE, wait for the installable server. This is for checking the research: ICE as it was measured, on one Linux
> workstation with an NVIDIA GPU.

Needs Linux, Docker, [uv](https://docs.astral.sh/uv/) and a running [Ollama](https://ollama.com) with `gemma4:e4b` and a model to answer.

```bash
export POSTGRES_USER=ice POSTGRES_PASSWORD=ice_local_dev POSTGRES_DB=ice_db
docker compose -f docker/docker-compose.yml up -d                       # PostgreSQL + pgvector
docker exec -i ice_postgres psql -q -U ice -d ice_db < docker/schema.sql   # a new, empty database only
uv sync && uv run alembic stamp head
uv run uvicorn src.api.main:app --port 8000
```

Then `POST` to `http://localhost:8000/v1/chat/completions`, OpenAI's format, with one `X-ICE-Conversation-ID` (any UUID) per chat.
Every setting and its default is in `src/api/config.py`. Fast checks: `uv run pytest tests/smoke -q -m quick`.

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
  author        = {Sonar, Deepesh},
  title         = {Rashomon Recall: What Makes a Memory System Win, Architecture or Benchmark?},
  year          = {2026},
  eprint        = {2612.34986},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2612.34986}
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
