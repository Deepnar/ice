#!/usr/bin/env bash
# Build paper 1's versions. Run from anywhere:
#   experiments/paper/build.sh arxiv       canonical source -> arxiv/ICE_paper_v2.pdf (not published)
#   experiments/paper/build.sh arxiv-zip   the upload for an arXiv replacement -> arxiv_upload.zip
#   experiments/paper/build.sh publish     copy the arXiv build over the published ICE_paper_v2.pdf
#   experiments/paper/build.sh trust4rsi   AAAI-27 workshop version
#   experiments/paper/build.sh dmlr        DMLR journal version
# Frozen records in submissions/*-20YY-MM/ are kept as submitted and are not rebuilt here.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

mk() { (cd "$1" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$2.tex"); }

case "${1:-}" in
  arxiv) mk "$HERE/arxiv" ICE_paper_v2 ;;
  arxiv-zip)
    rm -f "$HERE/arxiv_upload.zip"
    (cd "$HERE/arxiv" && zip -r -X "$HERE/arxiv_upload.zip" ICE_paper_v2.tex body.tex shared_preamble.tex ICE_references.bib generated)
    unzip -l "$HERE/arxiv_upload.zip" ;;
  publish)
    # README and an external link point at this exact path: it changes only when arXiv gets a new version
    cp "$HERE/arxiv/ICE_paper_v2.pdf" "$HERE/ICE_paper_v2.pdf" ;;
  trust4rsi) mk "$HERE/submissions/trust4rsi-aaai27" ICE_paper_trust4rsi ;;
  dmlr) mk "$HERE/submissions/dmlr" ICE_paper_dmlr ;;
  *) sed -n '2,8p' "$0"; exit 2 ;;
esac
