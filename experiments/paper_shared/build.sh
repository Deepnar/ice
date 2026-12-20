#!/usr/bin/env bash
# Build the papers (canonical, venue-agnostic):  experiments/paper_shared/build.sh [paper2|paper3|single|all]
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
  *) sed -n '2,3p' "$0"; exit 2 ;;
esac
