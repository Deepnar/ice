"""Draw a README's block-letter name as SVG, one file for light pages and one for dark.

As text the letters only line up when the reader's font has every block and box character at one width; on many
machines it does not, and the name falls apart. Drawn as shapes it looks the same everywhere.

    uv run python scripts/docs/draw_name_art.py "ICE RESEARCH" <repo>/assets/name
"""
import sys
from pathlib import Path

LETTERS = {
    "I": ["██╗", "██║", "██║", "██║", "██║", "╚═╝"],
    "C": [" ██████╗", "██╔════╝", "██║     ", "██║     ", "╚██████╗", " ╚═════╝"],
    "E": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"],
    "R": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔══██╗", "██║  ██║", "╚═╝  ╚═╝"],
    "S": ["███████╗", "██╔════╝", "███████╗", "╚════██║", "███████║", "╚══════╝"],
    "A": [" █████╗ ", "██╔══██╗", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "H": ["██╗  ██╗", "██║  ██║", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "L": ["██╗     ", "██║     ", "██║     ", "██║     ", "███████╗", "╚══════╝"],
    "P": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔═══╝ ", "██║     ", "╚═╝     "],
    " ": ["    "] * 6,
}
W, H = 10, 20          # one character cell
GAP = 2                # half the distance between the two lines of a box character
CX, CY = W / 2, H / 2
# which sides each box character reaches: (left, right, up, down)
SIDES = {"═": (1, 1, 0, 0), "║": (0, 0, 1, 1), "╔": (0, 1, 0, 1), "╗": (1, 0, 0, 1), "╚": (0, 1, 1, 0), "╝": (1, 0, 1, 0)}
INK = {"light": ("#1f2328", "#8c959f"), "dark": ("#f0f6fc", "#7d8590")}


def box(char: str, x: float, y: float) -> str:
    left, right, up, down = SIDES[char]
    if char == "═":
        return "".join(f"M{x:g} {y + CY + g:g}h{W}" for g in (-GAP, GAP))
    if char == "║":
        return "".join(f"M{x + CX + g:g} {y:g}v{H}" for g in (-GAP, GAP))
    out = ""
    side, end = (x, -1) if left else (x + W, 1), (y, -1) if up else (y + H, 1)
    for g in (-GAP, GAP):      # the outer line turns beyond the middle, the inner one before it
        corner_x, corner_y = x + CX + g * side[1], y + CY + g * end[1]
        out += f"M{side[0]:g} {corner_y:g}H{corner_x:g}V{end[0]:g}"
    return out


def draw(name: str) -> dict[str, str]:
    rows = ["".join(LETTERS[c][r] for c in name) for r in range(6)]
    width = max(len(r.rstrip()) for r in rows)
    blocks, lines = "", ""
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] == "█":
                end = c
                while end < len(row) and row[end] == "█":
                    end += 1
                blocks += f"M{c * W} {r * H}h{(end - c) * W}v{H}h{-(end - c) * W}z"
                c = end
                continue
            if row[c] in SIDES:
                lines += box(row[c], c * W, r * H)
            c += 1
    title = name.title().replace("Ice", "ICE").replace("Lsrep", "LSREP")
    return {
        mode: (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width * W} {6 * H}" role="img" aria-label="{title}">'
               f'<path shape-rendering="crispEdges" fill="{ink}" d="{blocks}"/>'
               f'<path fill="none" stroke="{shade}" stroke-width="1.6" d="{lines}"/></svg>\n')
        for mode, (ink, shade) in INK.items()
    }


if __name__ == "__main__":
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    for mode, svg in draw(sys.argv[1]).items():
        Path(f"{out}-{mode}.svg").write_text(svg, encoding="utf-8")
