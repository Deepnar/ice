# The ICE server: design for the first version (R3, stage A)

**Status: agreed with the maintainer, 2026-12-22 (section 9). Nothing here is built yet.** What exists today is
described in [ICE_Architecture.md](../ICE_Architecture.md); lines marked *new* do not exist yet.

**The goal, in one sentence:** someone who is not the author installs ICE with one line, connects a chat, and it remembers them the
next day.

## 1. What runs

```mermaid
flowchart TB
    subgraph apps["Whatever the person uses"]
        A["ICE's chat app (stage B)"]
        O["Other chat apps"]
        T["Coding tools (MCP)"]
        L["LSREP"]
    end
    subgraph docker["Started by one line (Docker)"]
        I["ICE: one program<br/>answers, searches memory, tidies up"]
        D[("Database<br/>PostgreSQL + pgvector")]
    end
    A --> I
    O --> I
    T --> I
    L --> I
    I <--> D
    I --> M["The model: Ollama on this computer,<br/>or an online one with a key"]
```

Two containers. ICE is already a single program: the API, the search and the background jobs run in one process, with no queue and no
separate worker. It carries two small models of its own, one that turns text into vectors and one that reorders search results.
The big model stays outside, so people keep the one they have.

**One server for everything.** All apps talk to the same ICE, so they share one memory.

## 2. How apps reach it

| Address | For | State |
|---|---|---|
| `/v1/chat/completions` | any chat app that speaks OpenAI's format | exists |
| `/v1/models` | the list chat apps ask for first | *new* |
| `/user-control/…`, `/memory-slots/…` | seeing and changing memory; ICE's own app | exists |
| MCP (`ice-mcp`) | coding tools | exists |
| `/lsrep/reset`, `/add`, `/recall` | testing ICE like any other memory; off unless switched on | *new* |
| `/doctor` | what is missing, in words | *new*; today there is only `/health`, which always says ok |

**Knowing which chat a message belongs to.** Today ICE reads its own header, `X-ICE-Conversation-ID`. No other app sends it, so each
message opens a new conversation and memory never builds up. *New:* without the header, ICE recognises a chat by its opening messages, which
every app sends again each time. An app's own small requests, such as "write a title for this chat", are answered but never stored.

An app also gets surprises today: ICE mixes its own status messages (what it classified, what it retrieved) into every answer's stream, which only ICE's
own app will understand. *New:* they are sent only to an app that asks for them.

### Talking to it before ICE's chat app exists

The one-line install ends with something to type into, so nobody is left with a server and no way to use it:

- **A plain chat page**, served by ICE itself at `http://localhost:8000`: a list of chats, one box to type in, and under each answer the memories it used.
  It is small on purpose. ICE's chat app takes its place at the same address in stage B.
- **ICE in the terminal** comes later as an app of its own, as good as Claude Code's (roadmap R3); there is no stand-in until then.
- **Any other chat app** can be given the address `http://localhost:8000/v1`, but ICE is not maintained for them.

**The rule that lets any front end be attached:** the page uses only addresses that any app can use, and so will ICE's chat app. If the page needs
something, the server gets an address for it. Nothing is wired in behind the scenes.

### What the chat app will need, and what the server has

| For the app | The server today | Stage A adds |
|---|---|---|
| send, stream, fall back when a model fails | yes | stop an answer half way |
| list, open, rename and search chats | **no** | yes |
| see which memories an answer used, and where from | partly: counts and legs in the stream | the memories themselves, saved with the answer |
| what a chat may read; incognito | yes | – |
| memory notes at three levels | yes | – |
| facts: look, correct, delete, see how they changed | only through the coding tools' door (MCP) | the same for apps |
| what ICE decided by itself, and undo | yes | also refuse |
| documents, on and off per chat | yes | upload from the app, not only a path on the server |
| import from ChatGPT, Claude, DeepSeek | yes, from a path | upload from the app |
| delete a chat for good, with a preview | yes | – |
| bookmarks, `/remember`, `/forget`, `/search` | yes | – |
| models: list, change, refresh | yes | online models with a key |
| projects and their decisions | only through MCP | the same for apps |
| settings | **no**: a file on the server | read and change the ones that are safe to change |
| backup and export | scripts only | yes |
| edit a message and branch from it | the table has room for it, nothing uses it | with the app, stage B |
| thumbs up and down; "search deeper"; pin a passage | **no** | with the app, stage B |

## 3. What happens to one message

Unchanged from the version the paper measured: is memory needed → search by words, by meaning, and in the stored facts → reorder → fit into
the budget, dated → the model answers → the exchange is stored and facts are written from it, each with its quote.

One change is planned. ICE fetches memory for most messages that need none (60 to 100% of them, by history). That costs time and tokens and can
pull an answer off topic. The fix must not start missing memory where it is needed, so it is measured both ways with LSREP before it is kept.

The parts the paper found no gain from stay switched off, as they were when measured. Removing them is decided one by one, later.

## 4. Installing

```
curl -fsSL <address>/install.sh | sh
```

1. Checks for Docker and says how to get it if it is missing.
2. Looks for Ollama, or asks for an online model's address and key. The key stays on this computer.
3. Looks at the graphics card and picks a set-up:

| This computer has | ICE's two small models run on | Facts are written by |
|---|---|---|
| an NVIDIA card | the card | a local model through Ollama, or an online one if the person chooses it |
| no NVIDIA card | – | not supported: the installer says so and stops |

4. Starts both containers, prepares the database and shows the address to give to a chat app.

Afterwards: `ice start`, `ice stop`, `ice update`, `ice doctor`, `ice backup`, `ice restore`.

*Needed for this:* the program's list of required packages holds several the server never uses, among them vLLM and SGLang; they go,
or the download is many gigabytes for nothing. The 50 or so database steps of the research period become one clean starting point.

## 5. Safe by default

- **Only this computer can reach it** until the person says otherwise. Today's development command listens on the whole network, the
  database's port is open too, and there is no sign-in.
- **Opening it to others needs a key**, created at that moment, and the database is never reachable from outside.
- **Text leaves the computer only for a model the person chose**, and ICE says so when an online model is picked.
- **Backup before every update**, and an update that fails goes back.

## 6. More than one person

Not in the first version, but the first version must not block it. **Proposal: one database per person, inside the same server.** Nothing in ICE
records who owns a memory today, so the other way, an owner on every row, means changing every search and every job, and one forgotten
filter shows a person someone else's memory. Separate databases cannot leak that way. The cost: memory shared by a team needs its own design later.

## 7. Order of work

| | Step | Done when |
|---|---|---|
| 0 | Measure ICE without a graphics card, on a normal laptop's processor | we know how long one message takes and can say who can use it |
| 1 | New repo `ice`: v3's code and its history, checked first, with only the packages it needs | the same tests pass as here |
| 2 | Two containers, the installer, `ice doctor` | a clean machine goes from nothing to an answer |
| 3 | `/v1/models`, recognising chats, the plain chat page | the page and one other chat app keep their memory across a restart |
| 3b | The addresses the chat app will need (table in section 2) | each has a test, and the page uses no other door |
| 4 | LSREP's three calls, and a run of `lite` | ICE scores as it did in the paper, within the noise |
| 5 | Fetch memory only when needed | fewer false fetches, and no drop in LSREP's score |
| 6 | Someone else installs it, without help | they come back the next day and it remembers |

## 8. Left for later, on purpose

ICE's full chat app and branching (stage B) · several people on one server (its own design, on section 6's proposal) · coding projects, web search,
teams (stage C).

## 9. Decided by the maintainer, 2026-12-22

1. **One database per person**, as in section 6.
2. **An NVIDIA graphics card is required** (changed the same day, after step 0). ICE's background model needs one anyway, so a machine without one was never
   a real home for it. The installer checks and says so. Macs and AMD cards are a later question (section 10, way 1).
3. **The app's repo gets a working name until arXiv v2**, `ice-server` (private at first, public since the evening of 2026-12-22). **⚑ TO DO AT ARXIV V2: rename `ice-server` to `ice`** (GitHub Settings, or `gh repo rename`), when v2 prints the research repo's new address.
   (Corrected 2026-12-22: creating even a private repo called `ice` takes the name and breaks every old link.) Its first lines point paper
   readers to `ice-research`.
4. **Every feature stays.** The first version is small in what it adds, not in what it keeps: whatever v3 can do is still there and reachable by an app.

## 10. Step 0, measured 2026-12-22: ICE without a graphics card

ICE's own two models on 8 processor threads (Core Ultra 9 275HX, beside other work), 256 real memory pieces from the paper's STORY prompts (median 142,
mean 434 tokens):

| Part | Time |
|---|--:|
| turn a question into a vector | 0.07 s |
| store: vectors for 4 short pieces | 0.6 s |
| rerank 24 pieces | 77 s |
| **rerank the 256 it uses now, by the same rate** | **about 13 minutes** |

So reranking is the whole problem, and it cannot simply go: on the six people it carries ICE's lead. To try, cheapest first, each judged by LSREP's evidence
found (no model needed) beside the present one:

1. the same model in llama.cpp's format, which also runs on Macs and AMD cards;
2. fewer candidates, and only the best-matching part of a long piece;
3. a much smaller reranker;
4. an online reranker, for people who already use an online model.

None is needed now: a graphics card is required (section 9). They matter if Macs or AMD cards are wanted later. The rate was taken while the machine was hot and busy, so a quiet one is faster;
it would have to be about a hundred times faster to matter.
