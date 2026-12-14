"""Generate the simple SVG diagrams used in the report and slides."""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#1F3864"
TEAL = "#2E7D7B"
LIGHT = "#F2F5FA"
WHITE = "#FFFFFF"
INK = "#1A1A1A"
MUTED = "#5B6573"


def esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def box(x, y, w, h, title, subtitle=None, fill=WHITE, stroke=NAVY, title_size=15,
        subtitle_size=12):
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    ]
    cx = x + w / 2
    if subtitle:
        parts.append(
            f'<text x="{cx}" y="{y + h / 2 - 5}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{title_size}" '
            f'font-weight="700" fill="{INK}">{esc(title)}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="{y + h / 2 + 16}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{subtitle_size}" '
            f'fill="{MUTED}">{esc(subtitle)}</text>'
        )
    else:
        parts.append(
            f'<text x="{cx}" y="{y + h / 2 + 5}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{title_size}" '
            f'font-weight="700" fill="{INK}">{esc(title)}</text>'
        )
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, label=None, color=NAVY):
    parts = [
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
        f'stroke-width="2.2" marker-end="url(#arrow)"/>'
    ]
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 8
        parts.append(
            f'<text x="{mx}" y="{my}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="11" '
            f'fill="{MUTED}">{esc(label)}</text>'
        )
    return "\n".join(parts)


def line(x1, y1, x2, y2, color=NAVY):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="2.2"/>')


def note(x, y, text, size=11, color=MUTED, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{size}" '
            f'fill="{color}">{esc(text)}</text>')


def svg(width, height, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{NAVY}"/>
  </marker>
</defs>
<rect width="100%" height="100%" fill="#FFFFFF"/>
{body}
</svg>
'''


def architecture():
    b = []
    b.append(box(20, 160, 170, 80, "Puzzle JSON", "data/puzzles/", fill=LIGHT))
    b.append(box(245, 160, 185, 80, "src/kenken.py", "model + validation", fill=LIGHT))
    b.append(box(490, 25, 185, 70, "Backtracking", "MRV + pruning", fill="#EAF2F8"))
    b.append(box(490, 145, 185, 70, "Genetic Algorithm", "population search", fill="#EAF2F8"))
    b.append(box(490, 265, 185, 70, "Memetic Algorithm", "GA + local search", fill="#EAF2F8"))
    b.append(box(735, 145, 185, 80, "src/metrics.py", "verify + measure", fill="#E8F5E9"))
    b.append(box(735, 25, 185, 70, "src/ui.py", "Tkinter GUI", fill="#FFF3E0"))
    b.append(box(735, 265, 185, 70, "src/experiments.py", "CSV / JSON / charts", fill="#FFF3E0"))
    b.append(arrow(190, 200, 245, 200))
    b.append(line(465, 60, 465, 300))
    b.append(arrow(430, 200, 465, 200))
    for cy in (60, 180, 300):
        b.append(arrow(465, cy, 490, cy))
    for cy in (60, 180, 300):
        b.append(line(675, cy, 710, cy))
    b.append(line(710, 60, 710, 300))
    b.append(arrow(710, 185, 735, 185))
    b.append(arrow(827, 145, 827, 95))
    b.append(arrow(827, 225, 827, 265))
    return svg(940, 360, "\n".join(b))


def backtracking():
    b = []
    b.append(box(40, 20, 320, 60, "Start", "empty grid", fill=LIGHT))
    b.append(box(40, 120, 320, 80, "Choose MRV cell", "fewest candidate values", fill="#EAF2F8"))
    b.append(box(40, 240, 320, 80, "Try next candidate", "row / column / cage checks", fill="#EAF2F8"))
    b.append(box(40, 360, 320, 80, "Assign and recurse", "record nodes, checks, backtracks", fill="#EAF2F8"))
    b.append(box(440, 360, 300, 80, "Complete and valid?", "independent verification", fill="#E8F5E9"))
    b.append(box(440, 240, 300, 80, "Return solution", "or prove no solution", fill="#E8F5E9"))
    b.append(arrow(200, 80, 200, 120))
    b.append(arrow(200, 200, 200, 240))
    b.append(arrow(200, 320, 200, 360))
    b.append(arrow(360, 400, 440, 400))
    b.append(arrow(590, 360, 590, 320, "yes"))
    b.append(note(390, 480, "Dead ends undo the last assignment and try the next candidate.", 11))
    b.append(note(390, 502, "Partial-cage pruning fails early when the target is unreachable.", 11))
    return svg(780, 510, "\n".join(b))


def ga():
    b = []
    b.append(box(40, 40, 220, 75, "Initialise", "row permutations", fill=LIGHT))
    b.append(box(300, 40, 220, 75, "Evaluate", "cages - conflicts", fill="#EAF2F8"))
    b.append(box(560, 40, 220, 75, "Select + crossover", "tournament parents", fill="#EAF2F8"))
    b.append(box(820, 40, 220, 75, "Guided mutation", "conflicted rows", fill="#EAF2F8"))
    b.append(box(820, 180, 220, 75, "Elitism + restart", "keep best, refresh half", fill="#EAF2F8"))
    b.append(box(560, 180, 220, 75, "Stop?", "solved / budget / time", fill="#E8F5E9"))
    b.append(box(300, 180, 220, 75, "Best individual", "verified solution", fill="#E8F5E9"))
    b.append(arrow(260, 77, 300, 77))
    b.append(arrow(520, 77, 560, 77))
    b.append(arrow(780, 77, 820, 77))
    b.append(arrow(930, 115, 930, 180))
    b.append(arrow(820, 217, 780, 217))
    b.append(arrow(560, 217, 520, 217))
    b.append(note(700, 310, "Repeat until a verified solution is found or a limit is reached.", 11))
    return svg(1080, 340, "\n".join(b))


def memetic():
    b = []
    b.append(box(40, 40, 220, 75, "Initialise", "row permutations", fill=LIGHT))
    b.append(box(300, 40, 230, 75, "Evaluate", "cages - conflicts", fill="#EAF2F8"))
    b.append(box(570, 40, 230, 75, "Select / crossover", "tournament parents", fill="#EAF2F8"))
    b.append(box(840, 40, 220, 75, "Mutate", "domain-preserving", fill="#EAF2F8"))
    b.append(box(840, 180, 220, 75, "Local search", "hill climbing", fill="#FFF3E0"))
    b.append(box(570, 180, 230, 75, "Elitism + restart", "keep best, refresh half", fill="#EAF2F8"))
    b.append(box(300, 180, 230, 75, "Stop?", "solved / budget / time", fill="#E8F5E9"))
    b.append(box(40, 180, 220, 75, "Best individual", "verified solution", fill="#E8F5E9"))
    b.append(arrow(260, 77, 300, 77))
    b.append(arrow(530, 77, 570, 77))
    b.append(arrow(800, 77, 840, 77))
    b.append(arrow(950, 115, 950, 180))
    b.append(arrow(840, 217, 800, 217))
    b.append(arrow(570, 217, 530, 217))
    b.append(arrow(300, 217, 260, 217))
    b.append(note(470, 310, "Local search refines promising children before the next generation.", 11))
    return svg(1100, 340, "\n".join(b))


if __name__ == "__main__":
    (OUT / "architecture.svg").write_text(architecture(), encoding="utf-8")
    (OUT / "backtracking.svg").write_text(backtracking(), encoding="utf-8")
    (OUT / "ga.svg").write_text(ga(), encoding="utf-8")
    (OUT / "memetic.svg").write_text(memetic(), encoding="utf-8")
    print("wrote diagrams to", OUT)
