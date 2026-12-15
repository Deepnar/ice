# Paper 1 — LSREP and frozen ICE v2

One paper, several versions. **All substantive edits land in `arxiv/ICE_paper_v2.tex`**; every
other live version is derived from it and uses the same vocabulary
(`notes/CLARITY_REWRITE.md`). Every number reports frozen system ICE v2, tag `v2-paper-eval`.
(`ICE_paper_v2` is paper *draft* 2, not system v2 — see `docs/CLEANUP.md`, 2026-08-29.)

## Layout

| Path | What it is | Status |
|---|---|---|
| `ICE_paper_v2.pdf` | **Published copy** — README and an external link point at this exact path. Replaced only when arXiv gets a new version (`build.sh publish`). | live link |
| `arxiv/` | Canonical source in arXiv's upload shape: `ICE_paper_v2.tex` (arXiv preamble), **`body.tex` (the paper itself — edit here)**, `shared_preamble.tex` (template-neutral tools), `ICE_references.bib`, `generated/`. arXiv runs BibTeX itself. arXiv:2609.16730 v1 = this source as of 2026-09-15; **v2 (announced 2026-12-15) = this source as of 2026-12-13** (d5046fa). | **live** |
| `submissions/trust4rsi-aaai27/` | AAAI-27 workshop *Trustworthy Evolution of AI Agents*: anonymous, AAAI-27 kit, 8 pp + appendix, non-archival. Inputs come from `../../arxiv/`. | submitted 2026-11-18, **not accepted 2026-12-10** (#84; non-archival). The PDF here is the submitted file. |
| `submissions/dmlr/` | Journal of Data-centric Machine Learning Research: named, DMLR template, no page limit. | **submitted 2026-12-13** (#351) — `ICE_paper_dmlr.tex` inputs `../../arxiv/body.tex`; official `dmlr2e.sty`, preprint mode (no invented volume/id). |
| `submissions/jmlr-2026-10/` | JMLR 26-3203, submitted 2026-10-07, desk-rejected 2026-11-18. Main + online appendix, cover letter, package, record. | frozen record |
| `submissions/nora-2026-09/` | NORA @ AACL-IJCNLP 2026 (#9), rejected 2026-10-06. ACL format. | frozen record |
| `submissions/tist-2026-08/` | ACM TIST `TIST-2026-08-0869`, rejected at AE stage 2026-08-28. | frozen record |
| `submissions/tmlr-2026-07/` | TMLR, desk-rejected twice (July and August 2026): first and reframed versions. | frozen record |
| `submissions/first-draft-2026-07/` | The original draft. | frozen record |
| `notes/` | Fidelity audit, revision plan, clarity-rewrite plan and glossary. | |
| `huggingface/` | Released v2 model cards, hashes, upload records. | |
| `generate_analysis_tables.py` | Writes `arxiv/generated/*.tex` from the frozen result files. | |
| `ARTIFACTS.md`, `CLAIM_AUDIT.md`, `NEXT_PASS.md` | Artifact scope, claim-to-evidence audit, pending paper work. | |

Frozen records hold their own copies of the inputs they were built with (unchanged since
2026-09-12) and their submitted PDFs byte-for-byte; they are never edited or rebuilt in place.

## Build

```bash
experiments/paper/build.sh arxiv       # canonical PDF (into arxiv/, not yet published)
experiments/paper/build.sh arxiv-zip   # the upload for an arXiv replacement
experiments/paper/build.sh publish     # only when arXiv receives the new version
experiments/paper/build.sh trust4rsi
experiments/paper/build.sh dmlr
```
