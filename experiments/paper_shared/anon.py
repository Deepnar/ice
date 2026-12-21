"""Anonymised copies of papers 2 and 3 (2026-12-02) and of the single paper, Rashomon (2026-12-21), for the maintainer's own use:
the same papers with nothing that says who wrote them — no author, affiliation or email; the author's own papers cited as
Anonymous, without their arXiv number; links to the repository (its address carries the username) left as plain names.
Built into experiments/<paper>/anon/ (gitignored). Fails if anything identifying is left in the PDF or its metadata.

    uv run --no-sync python experiments/paper_shared/anon.py [paper2|paper3|single]   # after build.sh; no argument: all three
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OWN = ("sonar2026lsrep", "sonar2026ice", "sonar2026answerkey")
PAPERS = {"paper2": ("paper2", "ICE_paper2"), "paper3": ("paper3", "LSREP_paper3"), "single": ("paper_single", "Rashomon")}
REPO = "https://github.com/Deepnar/ice"


def secrets(paper="paper2", main="ICE_paper2"):
    """What must not appear: read from the paper's own author block, so a changed name or affiliation is caught too."""
    tex = (ROOT / "experiments" / paper / f"{main}.tex").read_text()
    block = tex[tex.index(r"\author{"):tex.index(r"\date{}")]
    words = set(re.findall(r"[A-Z][a-z]{3,}", re.sub(r"\\\\[a-z]+", " ", block))) | set(re.findall(r"[\w.]+@[\w.]+", block))
    return {w for w in words if w not in {"Computer", "Engineering", "College", "Technology", "India"}} | {"2609.16730", "Deepnar", "deepnar"}


def build(paper, main):
    src, out = ROOT / "experiments" / paper, ROOT / "experiments" / paper / "anon" / "source"
    out.mkdir(parents=True, exist_ok=True)
    for f in [*src.glob("*.tex"), src / "references.bib"]:
        shutil.copy(f, out / f.name)
    shutil.copytree(src / "generated", out / "generated", dirs_exist_ok=True)
    tex = (out / f"{main}.tex").read_text()
    a, b = tex.index(r"\author{"), tex.index(r"\date{}")
    tex = tex[:a] + "\\author{Anonymous}\n\n" + tex[b:]
    tex = tex.replace(r"\begin{document}", "\\hypersetup{pdfauthor={Anonymous}}\n\\begin{document}", 1)
    (out / f"{main}.tex").write_text(tex)
    for f in out.glob("*.tex"):                         # the repository's address names its owner: names only, no link
        s = f.read_text()
        s = s.replace(r"\href{" + REPO + "/tree/main/#1}{\texttt{#2}}", r"\texttt{#2}")
        s = s.replace(r"at \url{" + REPO + "}", "in a public repository whose address is withheld for review")
        f.write_text(s)
    bib = (out / "references.bib").read_text()
    for key in OWN:
        m = re.search(r"@\w+\{" + key + r",.*?\n\}\n", bib, re.S)
        if not m:
            raise SystemExit(f"{paper}: {key} not in references.bib")
        e = re.sub(r"author(\s*)=(\s*)\{[^}]*\}", r"author\1=\2{{Anonymous}}", m.group(0))
        e = re.sub(r"\n\s*(eprint|archivePrefix|primaryClass|url|doi)\s*=[^\n]*", "", e)
        bib = bib.replace(m.group(0), e)
    (out / "references.bib").write_text(bib)
    subprocess.run(["latexmk", "-pdf", "-g", "-interaction=nonstopmode", "-halt-on-error", f"{main}.tex"], cwd=out,
                   stdout=subprocess.DEVNULL, check=True)
    pdf = out / f"{main}.pdf"
    text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    meta = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    raw = pdf.read_bytes().decode("latin-1")
    left = sorted(w for w in secrets(paper, main) if w.lower() in (text + meta).lower() or w in raw)
    if left:
        raise SystemExit(f"{pdf}: still identifies the author: {len(left)} word(s) of the author block, e.g. {left[0][:3]}...")
    final = out.parent / f"{main}_anonymous.pdf"        # the one PDF to read; its source and build files stay in source/
    shutil.move(pdf, final)
    return final


if __name__ == "__main__":
    for name in sys.argv[1:] or PAPERS:
        print(build(*PAPERS[name]).relative_to(ROOT))
    sys.exit(0)
