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
    # arXiv's file scanner cannot expand \GenDir / \PaperBib: it marks generated/ and the .bib as unused, proposes
    # deleting them, and reports "no bibliography" (13 Dec 2026). The zip carries copies with the literal paths
    # written in, plus the built .bbl; the sources (shared with the DMLR twin) are unchanged.
    mk "$HERE/arxiv" ICE_paper_v2
    rm -f "$HERE/arxiv_upload.zip"
    python3 - "$HERE/arxiv" "$HERE/arxiv_upload.zip" <<'PY'
import pathlib, re, sys, zipfile
src, out = pathlib.Path(sys.argv[1]), sys.argv[2]
literal = lambda t: t.replace("\\GenDir/", "generated/").replace("\\bibliography{\\PaperBib}", "\\bibliography{ICE_references}")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name in ("ICE_paper_v2.tex", "body.tex"):
        text = literal((src / name).read_text())
        if re.search(r"\\GenDir/|\\bibliography\{\\PaperBib\}", text):
            sys.exit(f"{name}: a path macro is left for arXiv's scanner")
        z.writestr(name, text)
    for name in ("shared_preamble.tex", "ICE_references.bib", "ICE_paper_v2.bbl"):
        z.write(src / name, name)
    for f in sorted((src / "generated").glob("*")):
        z.write(f, f"generated/{f.name}")
PY
    unzip -l "$HERE/arxiv_upload.zip" ;;
  publish)
    # README and an external link point at this exact path: it changes only when arXiv gets a new version
    cp "$HERE/arxiv/ICE_paper_v2.pdf" "$HERE/ICE_paper_v2.pdf" ;;
  trust4rsi) mk "$HERE/submissions/trust4rsi-aaai27" ICE_paper_trust4rsi ;;
  dmlr) mk "$HERE/submissions/dmlr" ICE_paper_dmlr ;;
  *) sed -n '2,8p' "$0"; exit 2 ;;
esac
