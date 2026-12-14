# KenKen Puzzle Solver — Submission Package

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
python docs\build_pdfs.py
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
