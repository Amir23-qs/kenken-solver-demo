"""Build the KenKen course submission PDFs.

The source of truth is the Markdown/HTML in ``docs/``. This script:
  1. substitutes the results-table placeholders from ``data/results/*.csv``;
  2. converts Markdown to HTML with Python-Markdown;
  3. prints the HTML to PDF with headless Chrome/Edge;
  4. adds page numbers and PDF metadata with pypdf + reportlab;
  5. writes everything to ``submission/`` and creates a zip package.

Usage:
    python docs/build_pdfs.py
    python docs/build_pdfs.py --only report
"""
from __future__ import annotations

import argparse
import html
import io
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import markdown
import pandas as pd
from pypdf import PdfReader, PdfWriter

try:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    HAVE_REPORTLAB = True
except ImportError:  # pragma: no cover - only used on machines without reportlab
    HAVE_REPORTLAB = False

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BUILD = DOCS / "build"
OUT = ROOT / "submission"
RESULTS = ROOT / "data" / "results"
BASE_URL = DOCS.resolve().as_uri() + "/"

PUZZLE_ORDER = {"4x4_easy": 0, "6x6_medium": 1, "9x9_hard": 2}
ALGO_ORDER = {"Backtracking": 0, "GA": 1, "Memetic": 2}

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def find_chrome() -> Path:
    for path in CHROME_CANDIDATES:
        if path.exists():
            return path
    found = shutil.which("chrome") or shutil.which("msedge")
    if found:
        return Path(found)
    raise RuntimeError("Chrome or Edge was not found. Install one or edit CHROME_CANDIDATES.")


CSS = r"""
@page { size: A4; margin: 18mm 18mm 20mm 18mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  font-family: "Segoe UI", Arial, sans-serif;
  color: #1f2937;
  font-size: 10.5pt;
  line-height: 1.55;
  margin: 0;
}
h1 { font-size: 24pt; color: #1F3864; margin: 0 0 4mm 0; line-height: 1.15; }
h2 {
  font-size: 15.5pt; color: #1F3864; margin: 8mm 0 3mm 0;
  padding-bottom: 2mm; border-bottom: 1.5pt solid #d9e2f3;
  break-after: avoid;
}
h3 { font-size: 12pt; color: #2E7D7B; margin: 6mm 0 2mm 0; break-after: avoid; }
p { margin: 0 0 3.2mm 0; text-align: justify; }
ul, ol { margin: 0 0 3.5mm 0; padding-left: 6mm; }
li { margin-bottom: 1.2mm; }
strong { color: #111827; }
a { color: #1F3864; text-decoration: none; }
code {
  font-family: Consolas, "Courier New", monospace; font-size: 8.8pt;
  background: #f1f5f9; padding: .4mm 1.2mm; border-radius: 1mm;
}
pre {
  background: #f8fafc; border: 1px solid #e2e8f0; border-left: 3pt solid #2E7D7B;
  padding: 3mm 4mm; border-radius: 2mm; overflow-x: auto;
  white-space: pre-wrap; font-size: 8.5pt; line-height: 1.4;
  break-inside: avoid;
}
pre code { background: none; padding: 0; }
table {
  width: 100%; border-collapse: collapse; margin: 4mm 0 5mm 0;
  font-size: 8.4pt; line-height: 1.3; break-inside: avoid;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th {
  background: #1F3864; color: #fff; text-align: left;
  padding: 2mm 2mm; font-weight: 600; border: 1px solid #1F3864;
}
td { padding: 1.7mm 2mm; border: 1px solid #dbe3ee; vertical-align: top; }
tbody tr:nth-child(even) { background: #f7f9fc; }
td.num, th.num { text-align: right; white-space: nowrap; }
.table-wide { font-size: 7.3pt; break-inside: auto; }
.table-wide th, .table-wide td { padding: 1.3mm 1.4mm; }
.yes { color: #1b7f3a; font-weight: 700; }
.no { color: #b42318; font-weight: 700; }
img { max-width: 100%; height: auto; display: block; margin: 4mm auto 2mm auto; }
img.chart { max-width: 130mm; }
.caption {
  text-align: center; color: #667085; font-size: 8.5pt;
  line-height: 1.35; margin: 0 0 5mm 0; break-before: avoid;
}
.title-block {
  background: #1F3864; color: #fff; padding: 10mm 11mm 9mm 11mm;
  border-radius: 3mm; margin: 0 0 8mm 0;
}
.title-block h1 { color: #fff; font-size: 26pt; margin: 1mm 0 3mm 0; }
.title-block .kicker {
  color: #9fd8d6; text-transform: uppercase; letter-spacing: 1.6pt;
  font-size: 8.5pt; font-weight: 700;
}
.title-block .subtitle { color: #dbe7f7; font-size: 13pt; line-height: 1.35; }
.title-block .meta { color: #b9c9e2; font-size: 9pt; margin-top: 3mm; }
.abstract {
  background: #f2f7fb; border-left: 4pt solid #2E7D7B;
  padding: 5mm 6mm; margin: 0 0 7mm 0;
  font-size: 10pt; line-height: 1.55;
}
.abstract p { margin: 0; }
.callout {
  background: #fff8e8; border-left: 4pt solid #d99a1e;
  padding: 4mm 5mm; margin: 4mm 0 5mm 0; font-size: 9.5pt;
}
.page-break { break-before: page; page-break-before: always; height: 0; }
"""


def esc(value) -> str:
    return html.escape(str(value), quote=False)


def is_na(value) -> bool:
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def fmt_int(value) -> str:
    if is_na(value):
        return "&mdash;"
    return f"{int(round(float(value))):,}"


def fmt_float(value, digits: int = 4) -> str:
    if is_na(value):
        return "&mdash;"
    return f"{float(value):.{digits}f}"


def fmt_pct(value) -> str:
    if is_na(value):
        return "&mdash;"
    return f"{float(value) * 100:.1f}%"


def fmt_ci(low, high) -> str:
    if is_na(low) or is_na(high):
        return "&mdash;"
    return f"{float(low) * 100:.1f}&ndash;{float(high) * 100:.1f}%"


def table_html(headers, rows, numeric_cols=(), classes: str = "") -> str:
    numeric_cols = set(numeric_cols)
    head = "".join(f'<th class="num">{h}</th>' if i in numeric_cols else f"<th>{h}</th>"
                   for i, h in enumerate(headers))
    body = []
    for row in rows:
        cells = "".join(
            f'<td class="num">{c}</td>' if i in numeric_cols else f"<td>{c}</td>"
            for i, c in enumerate(row)
        )
        body.append(f"<tr>{cells}</tr>")
    return (
        f'<table class="{classes}">'
        f"<thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body)}</tbody>"
        "</table>"
    )


def ordered_comparison() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "comparison.csv")
    df["_p"] = df["puzzle"].map(PUZZLE_ORDER).fillna(99)
    df["_a"] = df["algorithm"].map(ALGO_ORDER).fillna(99)
    return df.sort_values(["_p", "_a"]).drop(columns=["_p", "_a"])


def ordered_trials() -> pd.DataFrame:
    df = pd.read_csv(RESULTS / "trials.csv")
    df["_p"] = df["puzzle"].map(PUZZLE_ORDER).fillna(99)
    df["_a"] = df["algorithm"].map(ALGO_ORDER).fillna(99)
    df["_s"] = df["seed"].fillna(-1)
    return df.sort_values(["_p", "_a", "_s"]).drop(columns=["_p", "_a", "_s"])


def results_table_1() -> str:
    df = ordered_comparison()
    rows = []
    for _, r in df.iterrows():
        rows.append([
            esc(r["puzzle"]),
            esc(r["algorithm"]),
            fmt_int(r["trials"]),
            f'{fmt_int(r["solved_runs"])}/{fmt_int(r["trials"])}',
            fmt_pct(r["success_rate"]),
            fmt_ci(r["success_ci_low"], r["success_ci_high"]),
            fmt_float(r["avg_time"]),
            fmt_float(r["median_time"]),
            fmt_float(r["avg_best_fitness"]),
        ])
    headers = ["Puzzle", "Algorithm", "Trials", "Solved", "Success", "95% CI",
               "Avg time (s)", "Median (s)", "Avg best fitness"]
    return table_html(headers, rows, numeric_cols=range(2, 9), classes="results-table")


def results_table_2() -> str:
    df = ordered_comparison()
    rows = []
    for _, r in df.iterrows():
        rows.append([
            esc(r["puzzle"]),
            esc(r["algorithm"]),
            fmt_int(r["avg_evaluations"]),
            fmt_int(r["avg_generations"]),
            fmt_int(r["avg_restarts"]),
            fmt_int(r["avg_nodes"]),
            fmt_int(r["avg_backtracks"]),
            fmt_int(r["avg_constraint_checks"]),
        ])
    headers = ["Puzzle", "Algorithm", "Avg evals", "Avg gens", "Restarts",
               "Nodes", "Backtracks", "Checks"]
    return table_html(headers, rows, numeric_cols=range(2, 8), classes="results-table")


def trials_table() -> str:
    df = ordered_trials()
    rows = []
    for _, r in df.iterrows():
        solved = '<span class="yes">Yes</span>' if bool(r["solved"]) else '<span class="no">No</span>'
        seed = "&mdash;" if is_na(r["seed"]) else str(int(r["seed"]))
        rows.append([
            esc(r["puzzle"]),
            esc(r["algorithm"]),
            seed,
            solved,
            fmt_float(r["time_seconds"]),
            fmt_float(r["fitness"]),
            fmt_int(r["evaluations"]),
            fmt_int(r["generations"]),
            fmt_int(r["nodes"]),
            fmt_int(r["backtracks"]),
            fmt_int(r["constraint_checks"]),
            esc(r["stopped_by"]),
        ])
    headers = ["Puzzle", "Algorithm", "Seed", "Solved", "Time (s)", "Fitness",
               "Evals", "Gens", "Nodes", "Backtracks", "Checks", "Stopped by"]
    return table_html(headers, rows, numeric_cols=range(4, 11), classes="table-wide")


def ablation_table() -> str:
    df = pd.read_csv(RESULTS / "ablation_6x6.csv")
    solved_col = df["solved"].astype(str).str.lower().eq("true")
    df = df.assign(_solved=solved_col)
    rows = []
    for name, group in df.groupby("variant", sort=False):
        rows.append([
            esc(name),
            f'{fmt_int(group["_solved"].sum())}/{fmt_int(len(group))}',
            fmt_float(group["time_seconds"].mean()),
            fmt_float(group["fitness"].mean()),
            fmt_int(group["evaluations"].mean()),
            fmt_int(group["generations"].mean()),
        ])
    headers = ["Variant", "Solved", "Avg time (s)", "Avg fitness",
               "Avg evals", "Avg gens"]
    return table_html(headers, rows, numeric_cols=range(1, 6), classes="results-table")


def substitute_tables(text: str) -> str:
    text = text.replace("<!-- RESULTS_TABLE_1 -->", "\n\n" + results_table_1() + "\n\n")
    text = text.replace("<!-- RESULTS_TABLE_2 -->", "\n\n" + results_table_2() + "\n\n")
    text = text.replace("<!-- TRIALS_TABLE -->", "\n\n" + trials_table() + "\n\n")
    verdict = RESULTS / "ablation_6x6.csv"
    if verdict.exists():
        text = text.replace("<!-- ABLATION_TABLE -->", "\n\n" + ablation_table() + "\n\n")
    return text


def markdown_to_html(md_path: Path, title: str) -> Path:
    text = substitute_tables(md_path.read_text(encoding="utf-8"))
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
        output_format="html5",
    )
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<base href="{BASE_URL}">
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""
    BUILD.mkdir(parents=True, exist_ok=True)
    out = BUILD / f"{md_path.stem}.html"
    out.write_text(doc, encoding="utf-8")
    return out


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    chrome = find_chrome()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="kenken-chrome-") as profile:
        cmd = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-sync",
            "--metrics-recording-only",
            "--mute-audio",
            "--hide-scrollbars",
            "--allow-file-access-from-files",
            "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=8000",
            "--no-pdf-header-footer",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf_path.resolve()}",
            html_path.resolve().as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not pdf_path.exists() or pdf_path.stat().st_size < 1000:
        raise RuntimeError(
            "Chrome did not create a valid PDF.\n"
            f"exit code: {proc.returncode}\n"
            f"stdout: {proc.stdout[-2000:]}\n"
            f"stderr: {proc.stderr[-4000:]}"
        )


def stamp_pdf(pdf_path: Path, title: str, right_label: str = "Course Project") -> None:
    # pypdf 7 requires pages to be attached to a writer before merge_page().
    writer = PdfWriter(clone_from=str(pdf_path))
    if not writer.pages:
        raise RuntimeError(f"{pdf_path} has no pages")
    for index, page in enumerate(writer.pages, start=1):
        if HAVE_REPORTLAB:
            width = float(page.mediabox.width)
            height = float(page.mediabox.height)
            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=(width, height))
            c.setStrokeColor(HexColor("#d9e2f3"))
            c.setLineWidth(0.6)
            c.line(18 * mm, 12 * mm, width - 18 * mm, 12 * mm)
            c.setFont("Helvetica", 7.5)
            c.setFillColor(HexColor("#667085"))
            c.drawString(18 * mm, 8 * mm, "KenKen Puzzle Solver")
            c.drawRightString(width - 18 * mm, 8 * mm, right_label)
            c.setFont("Helvetica-Bold", 8)
            c.setFillColor(HexColor("#1F3864"))
            c.drawCentredString(width / 2, 8 * mm, str(index))
            c.save()
            overlay = PdfReader(io.BytesIO(buf.getvalue())).pages[0]
            page.merge_page(overlay)
    writer.add_metadata({
        "/Title": title,
        "/Author": "Amir Ashraf and team",
        "/Subject": "KenKen course project",
        "/Creator": "docs/build_pdfs.py",
        "/Producer": "Chrome + pypdf + reportlab",
    })
    tmp = pdf_path.with_suffix(".stamped.pdf")
    with tmp.open("wb") as handle:
        writer.write(handle)
    tmp.replace(pdf_path)


def add_metadata(pdf_path: Path, title: str) -> None:
    writer = PdfWriter(clone_from=str(pdf_path))
    writer.add_metadata({
        "/Title": title,
        "/Author": "Amir Ashraf and team",
        "/Subject": "KenKen course project",
        "/Creator": "docs/build_pdfs.py",
        "/Producer": "Chrome + pypdf",
    })
    tmp = pdf_path.with_suffix(".meta.pdf")
    with tmp.open("wb") as handle:
        writer.write(handle)
    tmp.replace(pdf_path)


def verify_pdf(pdf_path: Path) -> None:
    reader = PdfReader(str(pdf_path))
    pages = len(reader.pages)
    if pages == 0:
        raise RuntimeError(f"{pdf_path} has no pages")
    width = float(reader.pages[0].mediabox.width) / mm
    height = float(reader.pages[0].mediabox.height) / mm
    size_kb = pdf_path.stat().st_size / 1024
    print(f"  {pdf_path.name:<32} {pages:>2} pages  {width:6.1f} x {height:6.1f} mm  {size_kb:7.0f} KB")


def build_markdown(md_name: str, pdf_name: str, title: str, right_label: str = "Course Project") -> None:
    html_path = markdown_to_html(DOCS / md_name, title)
    pdf_path = OUT / pdf_name
    print(f"Building {pdf_name} ...")
    print_pdf(html_path, pdf_path)
    stamp_pdf(pdf_path, title, right_label)
    verify_pdf(pdf_path)


def build_cover() -> None:
    pdf_path = OUT / "Cover_Sheet.pdf"
    print("Building Cover_Sheet.pdf ...")
    print_pdf(DOCS / "cover_sheet.html", pdf_path)
    add_metadata(pdf_path, "KenKen Puzzle Solver — Cover Sheet")
    verify_pdf(pdf_path)


def build_slides() -> None:
    pdf_path = OUT / "07_Presentation.pdf"
    print("Building 07_Presentation.pdf ...")
    print_pdf(DOCS / "presentation.html", pdf_path)
    add_metadata(pdf_path, "KenKen Puzzle Solver — Presentation")
    verify_pdf(pdf_path)


def write_submission_readme() -> None:
    readme = OUT / "README.md"
    readme.write_text(
        """# KenKen Puzzle Solver — Submission Package

This folder contains the course submission PDFs generated from the project sources.

## Files

| File | Contents |
|---|---|
| `Cover_Sheet.pdf` | Generated course cover sheet |
| `Course_Cover_Sheet.docx` | Official Word cover sheet (KenKen option ticked) |
| `01_Team_and_Roles.pdf` | Team members, roles, and contribution matrix |
| `02_Project_Report.pdf` | Main written report |
| `03_Results_Appendix.pdf` | Experiment summary and per-trial evidence |
| `04_Paper_Reviews.pdf` | Six paper reviews |
| `05_References.pdf` | Consolidated bibliography |
| `06_Demo_Script.pdf` | Live demo plan and fallback |
| `07_Presentation.pdf` | 15-slide presentation |
| `07_Presentation_Outline.pdf` | Slide-by-slide speaker notes |
| `08_Submission_Checklist.pdf` | Final quality and submission checklist |

## Before submitting

Replace the course and team placeholders in the source files, then rebuild:

```powershell
python docs\\build_pdfs.py
```

The source files are in `docs/`:

- `cover_sheet.html`
- `01_team_and_roles.md`
- `02_project_report.md`
- `03_results_appendix.md`
- `04_paper_reviews.md`
- `05_references.md`
- `06_demo_script.md`
- `presentation.html`
- `07_presentation_outline.md`
- `08_submission_checklist.md`

## Known placeholders

- University name, faculty/department, course code, and instructor.
- Student IDs for members 2–6.
- Names, roles, and contribution percentages for members 2–6.
- Member 1 is pre-filled as **Amir Ashraf** (ID **212400979**) from the official cover
  sheet and repository author.
- The official Word cover sheet (`cover sheet kenken.docx`) is filled locally where the
  information is known; it still needs the remaining team, course, and signature fields.

## License

The repository README references MIT, but no `LICENSE` file exists. Decide the license
before public distribution.
""",
        encoding="utf-8",
    )


def make_zip() -> None:
    zip_path = OUT / "KenKen_Submission_Package.zip"
    zip_path.unlink(missing_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for pdf in sorted(OUT.glob("*.pdf")):
            archive.write(pdf, pdf.name)
        for docx in sorted(OUT.glob("*.docx")):
            archive.write(docx, docx.name)
        readme = OUT / "README.md"
        if readme.exists():
            archive.write(readme, readme.name)
    print(f"  {zip_path.name:<32} {zip_path.stat().st_size / 1024:7.0f} KB")


def build_all() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_cover()
    build_markdown("01_team_and_roles.md", "01_Team_and_Roles.pdf",
                   "KenKen Puzzle Solver — Team and Roles", "Supporting Document")
    build_markdown("02_project_report.md", "02_Project_Report.pdf",
                   "KenKen Puzzle Solver — Project Report", "Course Project Report")
    build_markdown("03_results_appendix.md", "03_Results_Appendix.pdf",
                   "KenKen Puzzle Solver — Results Appendix", "Supporting Document")
    build_markdown("04_paper_reviews.md", "04_Paper_Reviews.pdf",
                   "KenKen Puzzle Solver — Paper Reviews", "Supporting Document")
    build_markdown("05_references.md", "05_References.pdf",
                   "KenKen Puzzle Solver — References", "Supporting Document")
    build_markdown("06_demo_script.md", "06_Demo_Script.pdf",
                   "KenKen Puzzle Solver — Demo Script", "Supporting Document")
    build_slides()
    build_markdown("07_presentation_outline.md", "07_Presentation_Outline.pdf",
                   "KenKen Puzzle Solver — Presentation Outline", "Supporting Document")
    build_markdown("08_submission_checklist.md", "08_Submission_Checklist.pdf",
                   "KenKen Puzzle Solver — Submission Checklist", "Supporting Document")
    write_submission_readme()
    make_zip()


SINGLE_BUILDERS = {
    "cover": build_cover,
    "team": lambda: build_markdown("01_team_and_roles.md", "01_Team_and_Roles.pdf",
                                   "KenKen Puzzle Solver — Team and Roles", "Supporting Document"),
    "report": lambda: build_markdown("02_project_report.md", "02_Project_Report.pdf",
                                     "KenKen Puzzle Solver — Project Report", "Course Project Report"),
    "results": lambda: build_markdown("03_results_appendix.md", "03_Results_Appendix.pdf",
                                      "KenKen Puzzle Solver — Results Appendix", "Supporting Document"),
    "papers": lambda: build_markdown("04_paper_reviews.md", "04_Paper_Reviews.pdf",
                                     "KenKen Puzzle Solver — Paper Reviews", "Supporting Document"),
    "references": lambda: build_markdown("05_references.md", "05_References.pdf",
                                         "KenKen Puzzle Solver — References", "Supporting Document"),
    "demo": lambda: build_markdown("06_demo_script.md", "06_Demo_Script.pdf",
                                   "KenKen Puzzle Solver — Demo Script", "Supporting Document"),
    "slides": build_slides,
    "outline": lambda: build_markdown("07_presentation_outline.md", "07_Presentation_Outline.pdf",
                                      "KenKen Puzzle Solver — Presentation Outline", "Supporting Document"),
    "checklist": lambda: build_markdown("08_submission_checklist.md", "08_Submission_Checklist.pdf",
                                        "KenKen Puzzle Solver — Submission Checklist", "Supporting Document"),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        choices=["all", *SINGLE_BUILDERS],
        default="all",
        help="Build everything or a single document.",
    )
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.only == "all":
        build_all()
    else:
        SINGLE_BUILDERS[args.only]()
        write_submission_readme()
        make_zip()
    print("\nDone. PDFs are in:", OUT)


if __name__ == "__main__":
    main()
