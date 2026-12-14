<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>Submission Checklist</h1>
<div class="subtitle">What is complete, what still needs course-specific input, and how to verify the package</div>
<div class="meta">KenKen Puzzle Solver · December 2026</div>
</div>

<div class="callout">
<strong>Read this first.</strong> The technical content and PDFs are generated. The
course-specific fields (university, course code, instructor, team names/IDs, and
contribution percentages) are still placeholders because those details were not supplied.
Replace them in the source files, rebuild the PDFs, and re-check this list before
submitting.
</div>

## 1. Deliverables

| # | Deliverable | Source | PDF | Status |
|---|---|---|---|---|
| 1 | Cover sheet | `docs/cover_sheet.html`; official Word form | `submission/Cover_Sheet.pdf`; `submission/Course_Cover_Sheet.docx` | Generated; official form has KenKen ticked, course/team fields still partial |
| 2 | Team and roles | `docs/01_team_and_roles.md` | `submission/01_Team_and_Roles.pdf` | Generated; member fields are placeholders |
| 3 | Main report | `docs/02_project_report.md` | `submission/02_Project_Report.pdf` | Generated; complete technical content |
| 4 | Results appendix | `docs/03_results_appendix.md` | `submission/03_Results_Appendix.pdf` | Generated from saved CSV/JSON |
| 5 | Paper reviews | `docs/04_paper_reviews.md` | `submission/04_Paper_Reviews.pdf` | Generated; six reviews |
| 6 | References | `docs/05_references.md` | `submission/05_References.pdf` | Generated |
| 7 | Demo script | `docs/06_demo_script.md` | `submission/06_Demo_Script.pdf` | Generated |
| 8 | Presentation | `docs/presentation.html` | `submission/07_Presentation.pdf` | Generated; 15 slides |
| 9 | Presentation outline | `docs/07_presentation_outline.md` | `submission/07_Presentation_Outline.pdf` | Generated |
| 10 | Submission checklist | `docs/08_submission_checklist.md` | `submission/08_Submission_Checklist.pdf` | Generated |
| 11 | Submission package | — | `submission/KenKen_Submission_Package.zip` | Generated after the PDFs |

## 2. Course-specific fields to replace

Search the source files for `[` and replace every placeholder before the final build.

| Field | Where it appears | Current value |
|---|---|---|
| University name | `docs/cover_sheet.html` | `[University Name]` |
| Faculty / department | `docs/cover_sheet.html` | `[Faculty / Department]` |
| Course code / name | `docs/cover_sheet.html` | `[Course Code]` |
| Instructor name | `docs/cover_sheet.html` | `[Instructor Name]` |
| Submission date | `docs/cover_sheet.html` | `December 13, 2026` (edit if needed) |
| Team member names | `docs/cover_sheet.html`, `docs/01_team_and_roles.md`, `README.md` | Member 1 is pre-filled as `Amir Ashraf`; members 2–6 are placeholders |
| Student IDs | `docs/cover_sheet.html`, `docs/01_team_and_roles.md` | Member 1 is `212400979`; members 2–6 are `[ID]` |
| Roles and contributions | `docs/01_team_and_roles.md` | Placeholder roles and percentages |
| License choice | `README.md` | MIT claim with no `LICENSE` file |
| Official Word cover sheet | `submission/Course_Cover_Sheet.docx` | KenKen option ticked; Member 1 ID filled; names, course fields, and signatures still blank |

### Important note about the team table

The repository author is **Amir Ashraf**, and Member 1's ID is **212400979** from the
official cover sheet. The other members and their IDs were not available. Do not submit
the PDFs with placeholder IDs; replace them first.

## 3. Build commands

### 3.1 Rebuild all PDFs

```powershell
python docs\build_pdfs.py
```

The script writes the PDFs to `submission/` and prints the page count and file size for
each one.

### 3.2 Rebuild one document

```powershell
python docs\build_pdfs.py --only report
```

Supported names: `cover`, `team`, `report`, `results`, `papers`, `references`, `demo`,
`slides`, `outline`, `checklist`, `all`.

### 3.3 Rebuild the diagrams

```powershell
python docs\make_diagrams.py
```

### 3.4 Verify the code and results

```powershell
python -m pytest -q
python main.py --cli --puzzle 4x4_easy --algo backtracking
python -m src.experiments
```

`python -m src.experiments` rewrites `data/results/` and can take a few minutes because
the 9×9 GA runs reach the 30-second limit. Do not run it immediately before a demo
unless you have time to verify the new outputs.

## 4. PDF quality checks

- [ ] Every PDF opens in a standard viewer (Edge, Chrome, Acrobat).
- [ ] Page size is A4 for the documents; the slide deck is 16:9 landscape.
- [ ] Fonts render correctly (no missing glyphs or boxes).
- [ ] Tables are not cut off at the right edge.
- [ ] Figures and charts are legible at 100% zoom.
- [ ] Page numbers appear on the report and supporting documents.
- [ ] The cover sheet is exactly one page.
- [ ] The official Word cover sheet has the KenKen option ticked and all known fields typed.
- [ ] The slide deck is exactly 15 pages.
- [ ] The report's table numbers and figure numbers match the captions.
- [ ] No placeholder text remains in the final submission copy.

## 5. Content checks

- [ ] The report states the actual saved results: Backtracking 1/1 on all puzzles; GA
      2/3, 1/3, 0/3; Memetic 3/3, 3/3, 0/3.
- [ ] The report does not claim that GA or Memetic always solve 9×9.
- [ ] The report explains that the sample is three GA/MA trials on one machine.
- [ ] The report cites `data/results/comparison.csv` and `trials.csv`.
- [ ] The paper reviews distinguish peer-reviewed sources from the symposium
      presentation and preprints.
- [ ] The references use a consistent style and include DOIs/URLs where available.
- [ ] The demo script has a fallback path that does not depend on live execution.
- [ ] The team and roles page matches the actual contribution record.
- [ ] The license statement matches the repository contents.

## 6. Known limitations to disclose

These are already in the report, but keep them visible in the talk and the checklist:

1. **Heuristic reliability.** GA and Memetic are not guaranteed to solve every puzzle.
2. **9×9 difficulty.** GA and Memetic do not solve the saved 9×9 instance within the
   budget; Backtracking is the reliable choice.
3. **Small sample.** Three GA/MA trials per puzzle; one deterministic Backtracking run.
4. **Single machine.** Timings depend on the development machine.
5. **GUI startup.** Importing the experiments backend pulls in pandas and matplotlib,
   so startup is slower than necessary.
6. **Compare All.** Three quick trials, no cancel button, no live table progress.
7. **License gap.** `README.md` references MIT, but there is no `LICENSE` file.
8. **Screenshots.** The PDFs use diagrams and charts; GUI screenshots can be added if
   the course requires them.

## 7. Final package layout

```text
submission/
├── Cover_Sheet.pdf
├── Course_Cover_Sheet.docx
├── 01_Team_and_Roles.pdf
├── 02_Project_Report.pdf
├── 03_Results_Appendix.pdf
├── 04_Paper_Reviews.pdf
├── 05_References.pdf
├── 06_Demo_Script.pdf
├── 07_Presentation.pdf
├── 07_Presentation_Outline.pdf
├── 08_Submission_Checklist.pdf
├── README.md
└── KenKen_Submission_Package.zip
```

## 8. Sign-off

| Check | Owner | Date | Result |
|---|---|---|---|
| Technical content reviewed | | | |
| Results verified against CSV | | | |
| Team details completed | | | |
| Course template matched | | | |
| PDFs exported and opened | | | |
| Package zipped and uploaded | | | |

<div class="callout">
<strong>Bottom line.</strong> The technical package is complete and reproducible. The
only blocking items are course-specific: the report template, team names/IDs, instructor
and university details, and the license decision.
</div>
