<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>Presentation Outline</h1>
<div class="subtitle">Slide-by-slide plan for a 10-minute project defence</div>
<div class="meta">KenKen Puzzle Solver · December 2026</div>
</div>

<div class="callout">
<strong>How to use this document.</strong> The companion slide deck is
<code>docs/presentation.html</code> and the rendered PDF is
<code>submission/07_Presentation.pdf</code>. This outline gives the speaker notes,
timing, and evidence for each slide. It is intentionally shorter than the report: a
10-minute talk cannot cover every implementation detail.
</div>

## Talk structure

| Slide | Title | Time | Purpose | Evidence / visual |
|---|---|---|---|---|
| 1 | Title | 0:00–0:20 | Project, course, team | Title block |
| 2 | Why KenKen? | 0:20–0:55 | Motivation and CSP framing | 4×4 board / rules |
| 3 | Problem definition | 0:55–1:35 | Variables, domains, constraints | CSP diagram |
| 4 | Three solvers | 1:35–2:25 | Backtracking, GA, Memetic | Algorithm comparison table |
| 5 | Backtracking + MRV | 2:25–3:15 | Exact search and pruning | Backtracking flow diagram |
| 6 | GA | 3:15–4:00 | Representation and operators | GA flow diagram |
| 7 | Memetic | 4:00–4:40 | Local search hybrid | Memetic flow diagram |
| 8 | System architecture | 4:40–5:20 | Modules and data flow | Architecture diagram |
| 9 | Verification | 5:20–5:55 | Why fitness is not proof | Metrics / verification flow |
| 10 | Experimental setup | 5:55–6:25 | Fair comparison protocol | Configuration table |
| 11 | Results: time | 6:25–7:10 | Reliability and speed | Time chart + table |
| 12 | Results: success | 7:10–7:50 | Honest failure pattern | Success chart |
| 13 | Discussion | 7:50–8:35 | Limitations and lessons | Bullet points |
| 14 | Conclusion | 8:35–9:10 | Contributions and future work | Summary |
| 15 | Demo / thank you | 9:10–10:00 | Live or fallback demo | GUI / CLI / PDF |

## Slide notes

### Slide 1 — Title

- Project title: **KenKen Puzzle Solver**.
- Subtitle: **A Comparative Study of Backtracking, Genetic, and Memetic Algorithms**.
- Course name, instructor, team names and IDs.
- One-line hook: “Three AI approaches, one independently verified interface.”

### Slide 2 — Why KenKen?

- KenKen is a Latin-square puzzle with arithmetic cages.
- It is not just Sudoku with arithmetic: cages can cross rows and columns, and digits can
  repeat inside a cage as long as they do not repeat in a row or column.
- The project goal: solve 4×4, 6×6, and 9×9 puzzles, make the search visible, and compare
  exact and heuristic methods fairly.
- Visual: a simple 4×4 grid with cages highlighted.

### Slide 3 — Problem definition

- Variables: one per cell.
- Domains: `{1, ..., N}`.
- Constraints: row all-different, column all-different, one arithmetic constraint per
  cage.
- Input format: JSON with `size` and `cages`.
- Key point: structural validity is not the same as solvability. A puzzle can be
  well-formed but have no solution.

### Slide 4 — Three solvers

| Property | Backtracking | GA | Memetic |
|---|---|---|---|
| Search type | Exact | Evolutionary | Evolutionary + local search |
| Guarantee | Yes, given enough time | No | No |
| Seed | Not used | Yes | Yes |
| Main effort | Nodes, checks | Evaluations | Evaluations + local moves |
| Strength | Reliability | Exploration | Exploitation |

- Say: “The comparison is about failure modes and cost, not a single winner.”

### Slide 5 — Backtracking + MRV

- Choose the empty cell with the fewest candidates.
- Try a value, check row/column/cage constraints, recurse.
- Prune partial cages when the target is unreachable.
- Record nodes, backtracks, constraint checks.
- Visual: `docs/diagrams/backtracking.svg`.
- Key result: 9×9 solved in 10.734 s with 81 nodes, 5,778 backtracks, 2,277,351 checks.

### Slide 6 — Genetic Algorithm

- Individual: list of rows; each row is a permutation of 1..N.
- Fitness: satisfied cages / total cages − column duplicates / N².
- Operators: tournament selection, row-wise uniform crossover, guided mutation,
  elitism, restarts.
- Visual: `docs/diagrams/ga.svg`.
- Key limitation: high fitness is not a proof; the search can plateau.

### Slide 7 — Memetic Algorithm

- GA plus hill climbing on conflicted rows.
- Domain-preserving swaps only.
- Accept the best improving swap; stop at a local optimum or step limit.
- Visual: `docs/diagrams/memetic.svg`.
- Key result: solved 3/3 4×4 and 3/3 6×6 trials; 0/3 9×9 trials.

### Slide 8 — System architecture

- One shared puzzle model.
- Three solvers.
- Metrics layer verifies every result.
- GUI and experiment runner share the same backend.
- Visual: `docs/diagrams/architecture.svg`.
- Mention the live-progress event queue and daemon worker thread.

### Slide 9 — Verification

- The solver's own return value is not trusted.
- `run_with_metrics()` copies and resets the puzzle, runs the solver, then calls
  `is_solution()`.
- The check covers dimensions, rows, columns, and cages.
- Only a passing grid is counted as solved with fitness 1.0.
- Saved results: `reported_but_invalid = 0`.
- Say: “This is the most important design decision in the project.”

### Slide 10 — Experimental setup

- Puzzles: 4×4 easy, 6×6 medium, 9×9 hard.
- GA/MA: 3 trials, seeds 0–2; Backtracking: 1 deterministic run.
- 30-second wall-clock limit; budgets 20k/100k/200k evaluations.
- Environment: Windows 11, Python 3.14.3, pandas 3.1.1.
- Say: “Small sample, single machine. The confidence intervals are wide, and we report
  that.”

### Slide 11 — Results: time

- Backtracking: 0.0029 s, 0.0338 s, 10.734 s.
- GA: 0.6379 s, 11.1126 s, 30.0102 s.
- Memetic: 0.0426 s, 0.7078 s, 16.5012 s.
- Visual: `data/results/time_comparison.png`.
- Point out the 9×9 GA hitting the 30-second limit.

### Slide 12 — Results: success

- Backtracking: 1/1 on every puzzle.
- GA: 2/3, 1/3, 0/3.
- Memetic: 3/3, 3/3, 0/3.
- Visual: `data/results/success_rate.png`.
- Say: “The pattern is consistent: heuristics degrade as the grid grows.”

### Slide 13 — Discussion

- Backtracking is reliable but can be expensive; MRV and cage pruning matter.
- GA is the least reliable on larger grids; fitness plateaus and seed sensitivity.
- Memetic is the strongest heuristic but still misses 9×9.
- Limitations: 3 trials, one machine, GUI startup cost, no license file.
- Say: “We report failed runs as best attempts, not as solutions.”

### Slide 14 — Conclusion

- Delivered: solver, GUI, editor, live solving, comparison mode, tests, saved results.
- Main lesson: verification is what makes a solver trustworthy.
- Future work: AC-3, adaptive parameters, parallel evaluation, lazy imports, more
  trials, ILP/CP-SAT/SMT comparison, license and packaging.

### Slide 15 — Demo / thank you

- If live: follow `06_Demo_Script.pdf`.
- If not: show the GUI screenshot or run the CLI.
- End with the public repository URL and the project guide.
- Thank the audience and invite questions.

## Design notes

- Use a 16:9 layout with a navy/teal palette.
- Keep at most six bullet lines per slide.
- Use large numbers for results: “10.734 s”, “0/3”, “2,277,351 checks”.
- Do not put full paragraphs on slides; put them in the speaker notes.
- Use the same colours as the report: navy `#1F3864`, teal `#2E7D7B`, light `#F2F5FA`.
- Include the charts at full width; do not stretch them.
- Put the team names and course details on the title slide only.
- Add a small footer with the slide number and project name.

## Rehearsal checklist

- [ ] Talk through the deck once without notes; mark any slide over 45 seconds.
- [ ] Rehearse the live demo on the presentation machine.
- [ ] Prepare the fallback CLI commands and saved charts.
- [ ] Check that the 9×9 Backtracking run finishes within the session time.
- [ ] Confirm the PDF opens on the presentation machine.
- [ ] Have a backup copy of the PDFs on a USB drive or cloud folder.
- [ ] Arrive early to test the projector and font rendering.
