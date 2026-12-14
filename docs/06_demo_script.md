<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>Demo Script</h1>
<div class="subtitle">A reproducible 8–10 minute walkthrough of the GUI, CLI, and saved results</div>
<div class="meta">KenKen Puzzle Solver · December 2026</div>
</div>

<div class="callout">
<strong>Purpose.</strong> This script is written for a live course demonstration. It gives
the exact commands, what to click, what the audience should see, and what to say. It also
includes a fallback path in case the GUI or projector fails. The demo does not claim that
GA or Memetic always solve 9×9; that limitation is part of the story.
</div>

## 1. Before the demo (10 minutes before)

### 1.1 Environment check

Open PowerShell in the project root:

```powershell
cd "D:\Ai Department\First Term\KenKen Project"
python --version
python -m pytest -q
```

Expected result:

```text
381 passed, 1 skipped, 1 xfailed
```

The single expected failure documents the known GA limitation on a 9×9 custom puzzle
with a small budget. It is not a hidden failure.

### 1.2 Check the CLI

```powershell
python main.py --cli --puzzle 4x4_easy --algo backtracking
```

Expected: a solved 4×4 grid, a short timing line, and a verified-solution message. If
this fails, fix the environment before the live demo.

### 1.3 Open the materials

Have these ready in separate windows or tabs:

- `README.md` — setup and feature overview.
- `PROJECT_GUIDE.md` — file-by-file technical guide.
- `data/results/comparison.csv` — summary results.
- `data/results/time_comparison.png` and `success_rate.png` — charts.
- `submission/02_Project_Report.pdf` — the written report.
- `submission/07_Presentation.pdf` — the slide deck.

### 1.4 Close distractions

- Close other Tkinter windows so only one solver window is visible.
- Set the display to a readable resolution (1920×1080 or 1600×900).
- Turn off notifications.
- If recording, test the microphone and screen capture.

## 2. Demo at a glance

| Time | Segment | What is shown | Key message |
|---|---|---|---|
| 0:00–0:45 | Opening | Title slide and project goal | Three algorithms, one verified interface |
| 0:45–1:45 | The puzzle | 4×4 board, cages, rules | KenKen is a CSP, not just Sudoku with arithmetic |
| 1:45–3:15 | Backtracking | Live solve on 4×4 and 9×9 | Exact search is reliable; MRV and pruning matter |
| 3:15–4:45 | GA | 6×6 GA, seed 2, live generations | Heuristics explore; fitness is not proof |
| 4:45–6:00 | Memetic | 6×6 Memetic, compare with GA | Local search improves reliability |
| 6:00–7:15 | Compare All | 3 trials per algorithm | Same budgets; success/time trade-off |
| 7:15–8:15 | Verification | Failed GA run or saved 9×9 result | Independent verification prevents false claims |
| 8:15–9:00 | Results | Charts and table | What the data says, and what it does not |
| 9:00–10:00 | Close | Limitations and future work | Honest conclusions and next steps |

## 3. Opening (45 seconds)

**Say:**

> This is a KenKen solver with three AI approaches: exact Backtracking with the
> Minimum Remaining Values heuristic, a Genetic Algorithm, and a Memetic Algorithm that
> adds hill-climbing local search. The application supports 4×4, 6×6, and 9×9 puzzles,
> a custom puzzle editor, live solving, and a comparison mode. Every reported solution
> is checked independently before it is displayed.

**Show:** the GUI window with the 4×4 puzzle loaded.

## 4. The puzzle (1 minute)

**Do:**

1. Point to the grid and the cage outlines.
2. Point to a cage label, for example `3+`.
3. Explain the two rule families:
   - each row and column contains 1..N exactly once;
   - each cage's digits produce its target under `+`, `-`, `*`, `/`, or `=`.

**Say:**

> The row and column rules are global all-different constraints. The cages are local
> arithmetic constraints. That combination is what makes KenKen a constraint
> satisfaction problem. The solver has to satisfy both at once.

**Do not** spend time on the full history of KenKen. Keep the focus on the CSP framing.

## 5. Backtracking with MRV (1.5 minutes)

### 5.1 4×4 live solve

**Do:**

1. Select **4x4**.
2. Select **Backtracking**.
3. Leave the seed blank; Backtracking is deterministic.
4. Click **Solve Puzzle**.
5. If animation is on, let the audience see the partial assignments and backtracks.

**Say:**

> Backtracking fills one cell at a time. MRV chooses the empty cell with the fewest
> remaining candidates, so the most constrained cell is handled first. If a partial cage
> cannot reach its target, the branch is rejected immediately.

**Point to the metrics:** time, nodes, backtracks, constraint checks, verified status.

### 5.2 9×9 exact solve

**Do:**

1. Select **9x9**.
2. Keep **Backtracking**.
3. Click **Solve Puzzle**.
4. Wait for the result (about 11 seconds on the saved machine).

**Say:**

> On the saved 9×9 puzzle, Backtracking explores only 81 nodes but performs about 5,778
> backtracks and 2.28 million constraint checks. The node count is small because each
> node is expensive: MRV and cage pruning do a lot of work before the next node is
> chosen. The solver finishes in about 10.7 seconds.

**If the machine is slower:** switch to the saved result in the report and explain that
the timing is hardware-dependent. Do not claim a universal runtime.

## 6. Genetic Algorithm (1.5 minutes)

**Do:**

1. Select **6x6**.
2. Select **Genetic Algorithm**.
3. Enter seed **2**.
4. Click **Solve Puzzle**.
5. Let the live board update for a few generations.

**Say:**

> The GA represents an individual as a list of rows, and every row is a permutation of
> 1..N. That satisfies the row constraints by construction. The fitness rewards
> satisfied cages and penalises column duplicates. Selection, crossover, mutation, and
> restarts explore the space. The GA is not guaranteed to solve the puzzle; it can stop
> at a high-fitness grid that still has a conflict.

**Show:** the result. With seed 2 on the saved 6×6 puzzle, the GA finds a verified
solution in about 0.97 seconds (from `data/results/trials.csv`). If it fails on the demo
machine, that is a legitimate outcome; use it to make the verification point.

**Optional:** run seed 0 or 1 to show a failure. Do not cherry-pick only successes. The
saved experiment shows the GA solved 1 of 3 6×6 trials.

## 7. Memetic Algorithm (1.25 minutes)

**Do:**

1. Keep **6x6**.
2. Select **Memetic Algorithm**.
3. Enter seed **0**.
4. Click **Solve Puzzle**.

**Say:**

> The Memetic Algorithm is the GA plus local search. After crossover and mutation, it
> looks at rows with conflicts and tries domain-preserving swaps that improve fitness.
> This usually solves 4×4 and 6×6 faster and more reliably than the plain GA. On 9×9 it
> is still not guaranteed.

**Show:** the result and the metrics. On the saved 6×6 puzzle, all three Memetic trials
solved, with an average time of about 0.71 seconds.

**Compare:** open the saved `comparison.csv` or the report table. Point out that the
Memetic average is lower than the GA average on 6×6, but the sample is only three
trials.

## 8. Compare All (1.25 minutes)

**Do:**

1. Click **Compare All**.
2. Explain that it runs three quick trials per algorithm.
3. Let the table populate. On 9×9 it can take a few minutes; if time is short, use the
   saved `comparison.csv` instead.

**Say:**

> Compare All uses the same experiment backend as the saved results. It reports
> successful runs, success rate, average time, average fitness, evaluations, and
> algorithm-specific effort. Backtracking uses nodes and constraint checks; GA and
> Memetic use evaluations, generations, and restarts. Those metrics are not directly
> interchangeable, so the comparison is about reliability and cost, not a single
> winner.

**Show:** the success-rate and time charts from `data/results/`.

## 9. Verification and honest failure (1 minute)

**Show:** a failed GA run or the saved 9×9 GA result (0/3 solved, average best fitness
0.7237).

**Say:**

> A high fitness is not a solution. The metrics layer copies the puzzle, runs the
> solver, and calls the independent `is_solution()` check. Only a grid that passes every
> row, column, and cage is counted as solved. If a heuristic stops without a valid grid,
> the GUI labels it a best attempt, not a solution. This is why the saved results have
> zero `reported_but_invalid` cases.

**Optional:** show the `xfail` test that documents the GA 9×9 limitation. Explain that
the team chose to keep the limitation visible instead of weakening the assertion.

## 10. Results (45 seconds)

**Show:** the report's results table and the two charts.

**Say:**

> Backtracking solved all three puzzles, including 9×9 in 10.734 seconds. Memetic solved
> all 4×4 and 6×6 trials but no 9×9 trial. The GA solved 2 of 3 4×4 trials, 1 of 3 6×6
> trials, and 0 of 3 9×9 trials. The sample is small: three GA/MA trials per puzzle, one
> deterministic Backtracking run, and one machine. The confidence intervals are wide.
> The result is a clear reliability pattern, not a definitive benchmark.

**Do not** say "GA is useless." Say "GA is the least reliable of the three on these
instances and budgets."

## 11. Close (1 minute)

**Say:**

> The project delivers a complete solver, a live GUI, an independent verification layer,
> a reproducible experiment runner, and a test suite. The main lesson is that exact and
> heuristic search have different failure modes. Backtracking is reliable but can be
> expensive; GA and Memetic are fast on small puzzles but can miss hard ones. Verification
> is what makes the comparison trustworthy.

**Future work:**

- add AC-3 or stronger constraint propagation to Backtracking;
- tune GA and Memetic parameters adaptively;
- add a lazy import for the experiments backend to improve GUI startup;
- run more trials on multiple machines;
- add a proper license file;
- compare with ILP, CP-SAT, or SMT solvers.

## 12. Fallback plan

If the GUI fails:

1. Run the CLI:

```powershell
python main.py --cli --puzzle 4x4_easy --algo backtracking
python main.py --cli --puzzle 6x6_medium --algo memetic --verbose
```

2. Show the saved outputs:

```powershell
Get-Content data\results\comparison.csv
```

3. Open the charts:

```powershell
start data\results\time_comparison.png
start data\results\success_rate.png
```

4. Use the PDF report and slides to walk through the same story.

If the projector fails, share the PDFs and speak through the results table. The demo
does not depend on live execution.

## 13. Likely questions and short answers

**Why does Backtracking explore only 81 nodes on 9×9 but perform millions of checks?**
Because each node represents a cell choice, and MRV makes each choice highly informed.
The solver performs many candidate checks and cage-bound checks before it commits or
backtracks. Node count alone understates the work.

**Why is the GA weaker than the Memetic Algorithm?**
The GA explores globally but has no local repair. The Memetic Algorithm applies
hill-climbing swaps to conflicted rows, which exploits good candidates instead of
relying only on random mutation.

**Why not use GA for everything?**
Because it is not guaranteed and it degrades on larger grids. Backtracking is the
reliable choice for 9×9. The project reports this rather than hiding it.

**Why only three trials?**
The saved experiment is a course-scale demonstration, not a full benchmark. Three
trials show a reliability pattern, and the Wilson intervals make the uncertainty
explicit. More trials are future work.

**Why does the GUI take a few seconds to start?**
Importing the experiments backend also imports pandas and matplotlib. A lazy import is
listed as future work.

**Is the project licensed?**
`README.md` currently references MIT, but the repository does not include a `LICENSE`
file. This is a known packaging issue and should be fixed before public distribution.

**What was the team's contribution?**
See `01_Team_and_Roles.pdf`. Replace the placeholders with the final names, IDs, and
percentages before submission.

## 14. Post-demo checklist

- [ ] Close the GUI and any background Python processes.
- [ ] Confirm the PDFs open.
- [ ] Save any screenshots or recordings used during the demo.
- [ ] Collect questions that need a follow-up answer.
- [ ] If the demo used a different machine, note the hardware and timings in the report.
