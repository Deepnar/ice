"""Numbers that appear in a rewritten paper but not in its frozen source — each one must be
explained (a derived count, a new example) or it is an error. Rewrites change words, not results.

uv run python experiments/paper/notes/check_numbers.py NEW.tex [OLD.tex|git-rev:path]
Default OLD: the canonical source as committed at tag-free revision 47e6e0b (pre-rewrite)."""
import re
import subprocess
import sys

NUM = re.compile(r"(?<![A-Za-z\\])[-+−]?\d[\d,]*(?:\.\d+)?%?")


def numbers(tex):
    body = tex[tex.find("\\begin{document}"):] if "\\begin{document}" in tex else tex
    body = re.sub(r"(?<!\\)%.*", "", body)                       # comments
    body = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", body, flags=re.S)  # figure coordinates
    body = body.replace("{,}", ",")
    body = re.sub(r"\\(label|ref|cref|Cref|cite[pt]?|eqref|input|url|href)\{[^}]*\}", "", body)
    body = re.sub(r"\\(begin|end)\{[^}]*\}(\{[^}]*\})*", "", body)
    body = re.sub(r"(p|text|column)?width=?[0-9.]+|[0-9.]+(cm|mm|pt|em|ex|\\columnwidth|\\textwidth|\\linewidth)", "", body)
    out = set()
    for m in NUM.finditer(body):
        tok = m.group().replace("−", "-").replace(",", "").lstrip("+-")
        out.add(tok.rstrip("%"))
    return out


def read(arg):
    if arg.startswith("git-rev:"):
        rev, path = arg[8:].split(":", 1)
        return subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
    return open(arg).read()


if __name__ == "__main__":
    new = read(sys.argv[1])
    old = read(sys.argv[2] if len(sys.argv) > 2 else "git-rev:47e6e0b:experiments/paper/arxiv/ICE_paper_v2.tex")
    extra = sorted(numbers(new) - numbers(old), key=lambda x: (len(x), x))
    print(f"{len(extra)} number(s) in the new text that the source never states:")
    print(" ".join(extra) if extra else "(none)")
