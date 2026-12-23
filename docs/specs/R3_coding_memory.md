# Coding memory: what stays, what changes (R3, Coding tab)

**Status: decided 2026-12-23 (section 5). Nothing here is built.** It takes the October product plan's chapter on project documents, checks it against
the code, and against how this repo itself is run.

## 1. What coding ICE does today

Tried on fresh copies of two repos, 2026-12-23, `ice-server` 8fcdf9e:

| | `ice-server` (Python) | T3 Code (TypeScript) |
|---|--:|--:|
| things in the code map | 2,648 | 64 |
| time to read it the first time | 35 s | 3 s |
| the note an agent gets at the start of a session | the project's name and branch | the same |

**Good, and stays:** finding a function by name, with file, line and signature (0.01 s), also in edits not yet committed · following each commit · decisions with their reason, and what replaced them ·
limits a coding agent must respect, shown in every message · tasks linked to commits · dependencies, commands and database tables read from the project's own files · ten tools for any agent that speaks MCP.

**Not good enough:**

1. **Only Python is read** (`ast`; every file that does not end in `.py` is passed over).
2. **It starts empty and stays so** until someone records decisions, or talks about them in an ICE chat tied to the project. What is said to Claude Code, Codex or Pi never reaches ICE.
3. **The project's own documents are not read** ([E10](../ROADMAP.md#e10)).
4. **`ice-mcp` starts an ICE of its own** beside the running server, with its own copy of the models.
5. **Whether it helps a coding agent has never been measured.** The papers' tests are about conversations.

## 2. What this repo's way of working teaches

It is run on files: rules, traps, architecture, a roadmap, a session note, a record of every measurement. Two lessons, and they pull in opposite directions:

- **The habits work.** 194 traps, each a mistake that happened, looked up by title before similar work. A session note, so the next one starts where the last stopped. Decisions with their reason.
- **The files rot and grow.** Nine of them hold about 345,000 words, kept true by hand; the rules file once described parts deleted long before. Few people would keep that up, and an agent that reads them pays for it in every session.

So ICE offers the habits and keeps the files itself: written from what happened, each line with its source and date, replaced when it stops being true, and only the part that matters shown.

| Here, by hand | For a coder, by ICE | Exists |
|---|---|---|
| Traps | **Traps**: what went wrong, how it showed, what fixed it. Titles at the start; the whole entry when the work touches its files | the type `incident`, without these fields; nothing shows it |
| Session file, handoff | **Where we stopped**: done, left, open questions, from the finished session itself | the "welcome back" note, nearly empty |
| Architecture document | **Architecture**: modules, decisions, limits, written when asked for | yes, Python only |
| Roadmap | **Tasks**. An agent saying "done" does not close one; a commit or the person does | yes |
| Rules file | **The project's own** `AGENTS.md`, `CLAUDE.md`. Read, never changed; not repeated to an agent that already loads them | no |
| Records of runs, moves and finished work | nothing new: commits and decisions hold them | yes |

## 3. What to build, in this order

1. **One address for every agent** on the running server (`/mcp`), and one command that connects Claude Code, Codex, OpenCode and Pi to it.
2. **Coding sessions reach ICE**: the request and the final answer through `/memory/keep`, never the files and output the tools read. Decisions, limits and traps are then taken from them as from a chat.
3. **More languages**, by tree-sitter: TypeScript and JavaScript, Go, Rust, Java, C and C++, C#. Same map, same tools; anything else is still searchable as text by the agent itself.
4. **The project's documents**: README, `docs/`, rules files. Read again when they change, cut by heading, long ones offered by title. `.gitignore` respected, nothing outside the project followed, no secrets.
5. **Traps and "where we stopped"**, as in section 2, inside a fixed size (about 1,000 tokens at the start of a session).
6. **The Coding tab shows it**: limits, decisions, traps, tasks, architecture, each with its source, each correctable.

## 4. Rules

- The code as it is now wins over anything remembered. With several checkouts of one project, each fact says which one it is from.
- A rule the person wrote is never changed or outvoted by something ICE inferred; a conflict is shown.
- Nothing becomes a trap without an observed failure. A failed test that later passed is one story, not a standing warning.
- Commit hooks only with consent; other hooks untouched.
- **Kept only if it helps.** Before and after, same agent and model, on a set of tasks that depend on an earlier decision or trap, and some that depend on neither: finished correctly, tokens, time. The test is made before the feature.

## 5. Decided (maintainer, 2026-12-23)

- **It lives in ICE's database, and fills itself.** No files to keep.
- **The coding agent writes in the repo; ICE remembers.** ICE writes there only when asked to turn what it knows into a document (architecture, progress), and shows it first.
- **Something that looks like a trap is offered, not filed.** A small question where the person is working: add this as a trap, yes or no. No answer keeps nothing on the list; the exchange itself is remembered as always. The same small
  question serves anything else that needs a yes: a rule, a convention, a decision ICE is unsure of, a document to write, two things that may be one (maintainer, 2026-12-23). One kind of question for all of them, not one per feature. Decisions and tasks go on as they do now.
- **Agents are reached by MCP plus a short instruction or skill they already read.** To add to that: both depend on the model remembering to call. Where an agent has hooks (Claude Code, Codex, Pi, OpenCode), ICE's connection uses them, so the
  memory arrives and the exchange is kept without the model deciding; MCP and the skill are for looking deeper, and for agents without hooks. Which agent has which hook is checked when 2.1 is built.
