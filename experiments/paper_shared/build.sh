#!/usr/bin/env bash
# Build the papers (canonical, venue-agnostic):  experiments/paper_shared/build.sh [paper2|paper3|single|all]
#   single-arxiv   the single paper's arXiv upload -> experiments/paper_single/arxiv/Rashomon_arxiv.zip (test-built from the zip alone)
#   single-split   the mailing copy: main text + references, and the appendix, as two PDFs with the arXiv build's page numbers
# 1) regenerate every number from ALL_RESULTS.json  2) refuse a hand-typed result  3) latexmk
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
uv run --no-sync python experiments/paper_shared/generate_numbers.py
build() {
  local dir="$1" main="$2"
  uv run --no-sync python experiments/paper_shared/check_numbers.py "experiments/$dir/body.tex"
  (cd "experiments/$dir" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$main.tex" >/dev/null && echo "built experiments/$dir/$main.pdf")
}
case "${1:-all}" in
  paper2) build paper2 ICE_paper2 ;;
  paper3) build paper3 LSREP_paper3 ;;
  single) build paper_single Rashomon ;;
  all) build paper2 ICE_paper2; build paper3 LSREP_paper3; build paper_single Rashomon ;;
  single-arxiv)
    # as paper 1's arxiv-zip: arXiv's scanner cannot expand \PaperBib, so the zip carries the literal name, the built .bbl,
    # and exactly the files the build read (Rashomon.fls); it is then built from the zip alone in an empty folder
    build paper_single Rashomon
    out="experiments/paper_single/arxiv"; mkdir -p "$out"; rm -f "$out/Rashomon_arxiv.zip"
    python3 - experiments/paper_single "$out/Rashomon_arxiv.zip" <<'PY'
import pathlib, re, sys, zipfile
src, out = pathlib.Path(sys.argv[1]), sys.argv[2]
used = sorted({l[6:].strip().removeprefix("./") for l in (src / "Rashomon.fls").read_text().splitlines()
               if l.startswith("INPUT ") and not l[6:].startswith("/") and not re.search(r"\.(aux|out|toc|bbl|lof|lot)$", l)})
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in used:
        text = (src / name).read_text().replace("\\bibliography{\\PaperBib}", "\\bibliography{references}")
        if "\\bibliography{\\PaperBib}" in text:
            sys.exit(f"{name}: a path macro is left for arXiv's scanner")
        z.writestr(name, text)
    for name in ("references.bib", "Rashomon.bbl"):
        z.write(src / name, name)
print(len(used) + 2, "files")
PY
    t="$(mktemp -d)"; (cd "$t" && unzip -q "$ROOT/$out/Rashomon_arxiv.zip" && pdflatex -interaction=nonstopmode Rashomon.tex >/dev/null && pdflatex -interaction=nonstopmode Rashomon.tex >/dev/null \
      && echo "zip builds alone: $(pdfinfo Rashomon.pdf | grep Pages)") ; rm -rf "$t" ;;
  single-split)
    d="experiments/paper_single"; start=$(grep -oP 'newlabel\{app:more\}\{\{A\}\{\K[0-9]+' "$d/Rashomon.aux")
    qpdf "$d/Rashomon.pdf" --pages . 1-$((start - 1)) -- "$d/Rashomon_main.pdf"
    qpdf "$d/Rashomon.pdf" --pages . "$start"-z -- "$d/Rashomon_appendix.pdf"
    echo "main pages 1-$((start - 1)); appendix pages $start-end -> $d/Rashomon_{main,appendix}.pdf" ;;
  *) sed -n '2,5p' "$0"; exit 2 ;;
esac
