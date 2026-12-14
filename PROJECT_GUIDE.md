# KenKen Solver — Complete Project Guide

This document explains the whole project: what it does, why it matters, how the
pieces fit together, what every file is for, how the algorithms work, how the GUI
behaves, how results are measured, and what the current limitations are.

It is written for:

- a teammate who needs to understand or maintain the code;
- a lecturer or another team reviewing the project;
- anyone preparing the written report, presentation, or demo.

**Contents**

1. [Project at a glance](#1-project-at-a-glance)
2. [Why this project matters](#2-why-this-project-matters)
3. [Quick start](#3-quick-start)
4. [How the system fits together](#4-how-the-system-fits-together)
5. [Repository map](#5-repository-map)
6. [Every file explained](#6-every-file-explained)
7. [The three algorithms in detail](#7-the-three-algorithms-in-detail)
8. [Metrics, verification, and fairness](#8-metrics-verification-and-fairness)
9. [GUI walkthrough](#9-gui-walkthrough)
10. [Data formats](#10-data-formats)
11. [Testing and quality assurance](#11-testing-and-quality-assurance)
12. [Known limitations and design decisions](#12-known-limitations-and-design-decisions)
13. [How to extend the project](#13-how-to-extend-the-project)
14. [Course checklist](#14-course-checklist)
15. [Glossary](#15-glossary)
16. [Summary](#16-summary)

---

## 1. Project at a glance

**KenKen Solver** is a Python desktop application that solves KenKen puzzles with
three different Artificial Intelligence techniques:

| Algorithm | Type | Guarantees a solution? |
|---|---|---|
| **Backtracking with MRV** | Exact search | Yes, if given enough time |
| **Genetic Algorithm (GA)** | Evolutionary heuristic | No |
| **Memetic Algorithm (MA)** | GA + local search | No |

The project supports:

- predefined **4×4**, **6×6**, and **9×9** puzzles;
- a **custom puzzle editor** with validation, save, and load;
- a **Tkinter desktop GUI** for entering, solving, and watching puzzles;
- **live solving animation** for all three algorithms;
- independent solution verification, timing, and algorithm metrics;
- a **Compare All** table and a reproducible experiments pipeline;
- saved CSV, JSON, and chart outputs;
- a test suite covering the model, algorithms, metrics, experiments, and GUI.

The project follows the course's KenKen task description: implement Backtracking,
a Genetic Algorithm, and a Memetic Algorithm, let the user choose the algorithm,
show the solution and the solving process, and report time/correctness metrics.

**Public demo repository:** <https://github.com/Amir23-qs/kenken-solver-demo>

This is the shared copy for review. The original development repository is not
part of this share.

---

## 2. Why this project matters

### 2.1 It demonstrates core AI ideas

KenKen is a **constraint satisfaction problem**. A solution must satisfy:

1. every row contains each digit `1..N` exactly once;
2. every column contains each digit `1..N` exactly once;
3. every cage's arithmetic rule produces its target.

The project shows three very different ways to attack that problem:

- **Exact search** — Backtracking with the Minimum Remaining Values (MRV)
  heuristic and cage-based pruning.
- **Evolutionary search** — a Genetic Algorithm that evolves grids.
- **Hybrid search** — a Memetic Algorithm that combines evolution with
  hill-climbing local search.

This makes the project a compact demonstration of state-space search, heuristic
pruning, evolutionary operators, local search, and the trade-off between
completeness and speed.

### 2.2 It measures algorithms honestly

Many student projects report “solved” whenever a solver returns, even if the
returned grid is invalid. This project separates:

- what the solver **claims** (`reported_solved`);
- what an **independent verifier** confirms (`solved`);
- the **fitness** of a non-solution (`< 1.0`);
- why the solver stopped (`stopped_by`).

A grid is only called a solution after `KenKenPuzzle.is_solution()` checks every
row, column, and cage again. This is important academically: heuristic algorithms
are allowed to fail, but the project must not lie about success.

### 2.3 It is a complete software system

The project is not just a script. It includes:

- a clean puzzle model with validation and JSON round-tripping;
- reusable solvers with optional progress callbacks;
- a thread-safe GUI that never calls Tkinter from a worker thread;
- a reproducible experiment runner with equal budgets and seeds;
- saved results and charts;
- regression tests, including tests that use independent brute-force checks.

### 2.4 It supports fair comparison

GA and Memetic receive the **same evaluation budget** and consecutive seeds.
Backtracking is deterministic and is measured with nodes, backtracks, and
constraint checks instead of fitness evaluations. The experiments record the
configuration, environment, per-trial rows, and summary statistics so the results
can be reproduced later.

### 2.5 It is useful for the report and demo

The GUI provides a strong live demo: the user can watch cells being assigned and
removed during Backtracking, or watch the best individual improve across GA/MA
generations. The saved charts and CSVs provide material for the results section
of the report.

---

## 3. Quick start

### 3.1 Requirements

- Python 3 with Tkinter (Tkinter is included with standard Windows Python).
- The packages in `requirements.txt`:

```text
pandas>=2.0
matplotlib>=3.7
pytest>=7.0
```

### 3.2 Install

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On Linux/macOS the activation command is:

```bash
source venv/bin/activate
```

### 3.3 Run the GUI

```powershell
python main.py
```

### 3.4 Run the command-line interface

```powershell
python main.py --cli --puzzle 4x4_easy --algo backtracking
python main.py --cli --puzzle 6x6_medium --algo ga --pop-size 300 --generations 500
python main.py --cli --puzzle 6x6_medium --algo memetic --verbose
```

### 3.5 Run the tests

```powershell
python -m pytest
```

Tkinter tests need a graphical display. On a headless machine they are skipped
automatically where the test setup cannot create a window.

### 3.6 Run the experiments

```powershell
python -m src.experiments
```

This writes the comparison files and charts into `data/results/`.

---

## 4. How the system fits together

```text
data/puzzles/*.json
        |
        v
src/kenken.py
  KenKenPuzzle + Cage
  validation, domains, JSON
        |
        +------------------+------------------+
        |                  |                  |
        v                  v                  v
src/backtracking.py   src/genetic.py    src/memetic.py
  exact MRV search     GA               GA + hill climbing
        |                  |                  |
        +------------------+------------------+
                           |
                           v
                     src/metrics.py
              run_with_metrics, run_trials
              independent verification
                     /            \
                    v              v
             src/ui.py      src/experiments.py
          live desktop GUI   CSV/JSON + charts
```

A typical solve follows this path:

1. A puzzle JSON file is loaded by `src/kenken.py`.
2. The GUI or CLI selects one of the three solvers.
3. The solver receives a fresh copy of the puzzle.
4. Backtracking returns `True`/`False`; GA/MA return
   `(best_individual, best_fitness, history)`.
5. `src/metrics.py` independently verifies the result and builds a `Metrics`
   object.
6. The GUI displays the board and metrics, or the experiments code writes the
   results to disk.

A key design rule is that **progress reporting is optional**. When
`on_progress=None` (the default), the solvers behave exactly as they did before
the live-view feature was added. The GUI passes a callback; the CLI and
experiments do not.

---

## 5. Repository map

```text
KenKen Project/
├── main.py                      # GUI/CLI entry point
├── README.md                    # short project overview and usage
├── PROJECT_GUIDE.md             # this detailed guide
├── requirements.txt             # pandas, matplotlib, pytest
├── .gitignore                   # generated/cache files to ignore
│
├── data/
│   ├── puzzles/
│   │   ├── 4x4_easy.json
│   │   ├── 6x6_medium.json
│   │   └── 9x9_hard.json
│   └── results/
│       ├── .gitkeep
│       ├── comparison.csv
│       ├── trials.csv
│       ├── results.json
│       ├── time_comparison.png
│       └── success_rate.png
│
├── src/
│   ├── __init__.py
│   ├── kenken.py
│   ├── backtracking.py
│   ├── genetic.py
│   ├── memetic.py
│   ├── metrics.py
│   ├── experiments.py
│   ├── settings.py
│   ├── progress.py
│   └── ui.py
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── helpers.py
    ├── test_algorithm_improvements.py
    ├── test_algorithms_all.py
    ├── test_backtracking.py
    ├── test_custom_puzzles.py
    ├── test_experiments.py
    ├── test_genetic.py
    ├── test_independent_checks.py
    ├── test_kenken.py
    ├── test_memetic.py
    ├── test_metrics.py
    ├── test_progress_events.py
    ├── test_target_unrestricted.py
    └── test_tk_ui.py
```

Generated folders such as `.pytest_cache/`, `__pycache__/`, and any virtual
environment are intentionally ignored by Git. They are not part of the project
source.

---

## 6. Every file explained

### 6.1 Root files

#### `main.py`

The entry point.

- `python main.py` without arguments launches the Tkinter GUI.
- `python main.py --cli ...` runs the original command-line interface.
- CLI options: `--puzzle`, `--algo {backtracking,ga,memetic}`, `--verbose`,
  `--generations`, and `--pop-size`.
- The CLI loads a puzzle, chooses the solver, calls `run_with_metrics()`, prints
  the solution (or the unchanged puzzle if no solution was found), and prints
  algorithm, size, solved status, time, fitness, and iterations.
- `main()` dispatches to `src.ui.main()` by default, so the desktop app is the
  primary experience while the CLI remains available.

#### `README.md`

The short, user-facing overview: project description, setup, GUI/CLI/experiment
usage, known limitations, project structure, team placeholders, and license note.
It is the first file a new reader should open.

#### `PROJECT_GUIDE.md`

This file. It is the deep technical and conceptual explanation of the project.

#### `requirements.txt`

The third-party packages needed by the experiments and tests:

- `pandas` — CSV and tabular result handling;
- `matplotlib` — result charts;
- `pytest` — test runner.

The solvers, puzzle model, and GUI use only the Python standard library
(including Tkinter), so the core solver can run without pandas/matplotlib.

#### `.gitignore`

Prevents generated and local files from being committed:

- Python bytecode and `__pycache__/`;
- pytest cache;
- build/distribution folders;
- virtual environments;
- `.env`, IDE folders;
- generated `data/results/*.csv` and `data/results/*.png`.

The sample results are deliberately force-added in the shared demo copy so
reviewers can see the outputs without running the experiments.

---

### 6.2 `src/` — the application source

#### `src/__init__.py`

An empty package marker that makes `src` importable as a Python package.

#### `src/kenken.py`

The core puzzle model. Everything else depends on it.

Key contents:

- **`PuzzleError`** — a `ValueError` subclass with an `errors` list, used for
  clear validation and load/save errors.
- **`SUPPORTED_SIZES = {4, 6, 9}`** — the only accepted grid sizes.
- **`normalize_operation()`** — maps aliases such as `x` and `X`, plus
  surrounding whitespace, to the canonical `+`, `-`, `*`, `/`, or `=` symbols.
- **`check_values()`** — checks one cage:
  - single cell: value equals target;
  - `+`: sum equals target;
  - `*`: product equals target;
  - `-`: largest minus the rest equals target (`-` cages are validated to
    exactly two cells);
  - `/`: larger divided by smaller equals target with exact divisibility.
- **`Cage`** — stores cells, operation, and target. `is_satisfied()` treats
  unfinished cages as not yet violated; `label()` produces labels such as `11+`
  or a single-cell target.
- **`partial_possible()`** — pruning helper: can the remaining empty cells still
  reach the cage target? It uses arithmetic bounds for `+`/`*` and small
  enumeration for `-`/`/`.
- **`is_connected()`** — checks that a cage is one edge-connected region.
- **`validate_cage_definition()`** — validates cells, operation, target, and
  connectivity. Any integer target is structurally allowed; mathematical
  solvability is separate.
- **`validate_puzzle_data()`** — validates the whole JSON structure: supported
  size, at least one cage, no cell in two cages, and (unless
  `allow_incomplete=True`) every cell covered.
- **`KenKenPuzzle`** — the main puzzle object:
  - `size`, `cages`, `grid`, `cell_to_cage`, `steps`, `history`,
    `constraint_checks`, `domains`;
  - `_compute_domains()` — precomputes possible values per cell from the initial
    constraints;
  - `is_row_valid()`, `is_col_valid()`, `is_cage_possible()`,
    `is_consistent()` — constraint checks used by backtracking;
  - `candidate_values()` — all values that satisfy the current constraints;
  - `empty_cells()`;
  - `is_solution()` / `solved_with()` — **independent** verification of a full
    grid;
  - `is_solved()`, `reset()`, `copy()`, `validate()`, `__str__()`.
- **JSON helpers**:
  - `puzzle_to_dict()`, `puzzle_from_dict()`;
  - `puzzle_from_json_text()`, `load_puzzle_from_json()`;
  - `save_puzzle_to_json()` — refuses to save invalid puzzles;
  - `safe_file_name()` — sanitizes user names and blocks path escapes;
  - `list_puzzle_names()`, `find_puzzle_path()`.

The model is intentionally dependency-free and is used by the CLI, GUI, solvers,
experiments, and tests.

#### `src/backtracking.py`

The exact solver.

**`solve_backtracking(puzzle, stats=None, time_limit=None, max_nodes=None, seed=None, on_progress=None)`**

- Solves in place and returns `True` only for a complete valid solution.
- Uses **MRV**: at every step it scans the empty cells and chooses the one with
  the fewest candidate values.
- Tries candidate values in order, recurses, then removes the value and counts a
  backtrack.
- Cage pruning comes from `KenKenPuzzle.candidate_values()` and
  `partial_possible()`.
- `stats` records nodes, backtracks, constraint checks, `aborted`, and
  `stopped_by`.
- `time_limit` and `max_nodes` bound the search; hitting a bound sets
  `aborted=True` and `stopped_by="limit reached"`.
- `seed` is accepted for interface compatibility but ignored: backtracking is
  deterministic.
- `on_progress` emits `start`, `assign`, `backtrack`, `conflict`,
  `solution_found`, `stopped`, and `failed` events. With no callback, no progress
  work is done.

**`count_solutions(puzzle, limit=1, time_limit=None)`**

Copies and resets the puzzle, then counts up to `limit` solutions without changing
the caller's puzzle. Used to prove that some puzzles are unsolvable and to test
the solver independently.

#### `src/genetic.py`

The Genetic Algorithm.

Representation:

- An **individual** is a list of `N` rows.
- Every row is a permutation of `1..N`, so row constraints are always satisfied.
- Column uniqueness and cage satisfaction are handled by the fitness function.

Key functions:

- **`random_individual()`** — builds random row permutations, optionally keeping
  each cell inside its domain.
- **`compute_fitness()`** — the original fitness scale:
  `satisfied cages / total cages - column duplicates / (N*N)`.
  It is exactly `1.0` only for a full valid solution. The raw scale is usually
  positive but can go negative on poor grids; `run_with_metrics()` clamps
  reported non-solution fitness to `[0.0001, 0.9999]`.
- **`conflicted_cells()` / `conflicted_rows()`** — identify cells/rows involved
  in cage or column violations; used for guided mutation.
- **`tournament_selection()`** — picks the best of `k` random individuals.
- **`crossover()`** — row-wise uniform crossover: each child row is inherited
  whole from one parent.
- **`mutate()`** — row swaps that preserve row permutations and (where possible)
  cell domains. With `hot_rows`, conflicted rows mutate at a higher rate.
- **`solve_ga()`** — the driver:
  - initial population;
  - fitness evaluation and elitism;
  - tournament selection, crossover, guided mutation;
  - optional restarts after `patience` stagnant generations;
  - `max_evaluations`, `time_limit`, `generations` limits;
  - deterministic with `seed`;
  - returns `(best, best_fitness, history)`;
  - `stats` records evaluations, generations, restarts, history, eval history,
    stopped reason, seed, and fitness;
  - `on_progress` emits `start`, `generation`, `solution_found`, and `stopped`
    events.

GA is a heuristic: a high fitness is not a proof, and it may stop before finding
a valid grid.

#### `src/memetic.py`

The Memetic Algorithm: GA plus local search.

- **`hill_climb()`** — pruned first-improvement hill climbing:
  - examines conflicted rows in shuffled order;
  - only considers swaps involving conflicted cells (a pruning rule);
  - evaluates candidate row swaps, applies the best improving swap, and stops at
    a local optimum or after `max_steps`;
  - can record the number of improving moves in `trace`.
- **`local_search()`** — backward-compatible wrapper around `hill_climb`; it never
  returns a worse fitness.
- **`solve_memetic()`** — the driver:
  - same population/selection/crossover/mutation structure as GA;
  - applies local search to the initial population and periodically to children;
  - parameters: `local_search_freq`, `local_search_rate`,
    `local_search_steps`;
  - `guided_mutation` defaults to `False` here;
  - elitism, restarts, evaluation budget, time limit, seed, stats, and progress
    events work like GA;
  - progress details include `local_search_steps` and `restarts`.

Memetic is usually stronger than GA on the medium puzzles, but it is still not
guaranteed to solve the hardest grids.

#### `src/metrics.py`

The measurement and verification layer.

- **`Metrics`** — a dataclass holding:
  algorithm, solved, time, fitness, puzzle size/name, reported solved, seed,
  nodes, backtracks, constraint checks, evaluations, generations, restarts,
  history, evaluation history, solution, stopped-by reason, and iterations.
- **`run_with_metrics()`**:
  - copies and resets the puzzle so the caller's puzzle is never modified;
  - runs the solver with `stats` and `seed` as appropriate;
  - extracts the solver's result;
  - independently verifies the solution with `puzzle.is_solution()`;
  - records `solved` only if that verification passes;
  - clamps non-solution fitness to `[0.0001, 0.9999]`;
  - records why the solver stopped.
- **`run_trials()`** — runs several trials with consecutive seeds for GA/MA;
  Backtracking is deterministic and receives no seed.
- **`metrics_row()`** — flattens a `Metrics` object for CSV/JSON, removing grids
  and histories.
- **`summarize()`** — computes mean, median, min, max, standard deviation,
  success rate, Wilson confidence interval, average evaluations/nodes/backtracks/
  checks/generations/restarts, and `reported_but_invalid`.
- **`wilson_interval()`** — a statistically sound confidence interval for
  success rates, especially useful with only 3 trials.

This module is the reason the project can claim correctness honestly.

#### `src/experiments.py`

The reproducible comparison pipeline.

- **`experiment_config()`**:
  - loads each puzzle and resolves its name/path;
  - looks up `settings_for(size)`;
  - sets a shared evaluation budget for GA and Memetic;
  - builds GA and MA parameter dictionaries;
  - adds Backtracking run count and time limit;
  - records consecutive seeds and the full configuration.
- **`run_experiments()`**:
  - runs Backtracking, GA, and Memetic on every configured puzzle;
  - uses `run_trials()` and `summarize()`;
  - returns `(summary, rows)`.
- **`save_results()`**:
  - writes `comparison.csv` (summary);
  - writes `trials.csv` (individual runs);
  - writes `results.json` with environment, config, summary, and runs;
  - optionally writes `time_comparison.png` and `success_rate.png`.
- **`_write_charts()`** — grouped bar charts for time and success rate.
- **`main()`** — CLI:
  - default puzzles: `4x4_easy`, `6x6_medium`, `9x9_hard`;
  - `--trials 3`, `--bt-runs 1`, `--seed 0`, `--quick`;
  - default `--time-limit 30.0`;
  - `--no-charts`, `--out data/results`;
  - validates puzzle files before running.

The default 30-second limit gives the 9×9 Backtracking run enough time to finish
on the development machine.

#### `src/settings.py`

Per-size algorithm presets:

| Size class | Grid | Budget | GA | Memetic |
|---|---|---:|---|---|
| small | 4×4 | 20,000 | pop 100, 200 gens, mutation 0.10, tournament 3, patience 15 | pop 30, 100 gens, mutation 0.15, local search 20 steps |
| medium | 6×6 | 100,000 | pop 300, 500 gens, mutation 0.05, tournament 5, patience 15 | pop 50, 200 gens, mutation 0.15, local search 20 steps |
| large | 9×9 | 200,000 | pop 300, 1,000 gens, mutation 0.05, tournament 5, patience 15 | pop 30, 300 gens, mutation 0.15, local search 20 steps |

`settings_for(size)` selects the class. These are tuned starting points, not
guarantees. The GUI uses these raw presets and shows the active one under the
algorithm selector. The experiment runner gives Memetic the GA generation count,
so comparisons use the same evaluation budget, generation limit, and time limit
for both evolutionary methods.

#### `src/progress.py`

The tiny, dependency-free live-progress model.

- **`SolverProgress`** — dataclass with:
  - `event_type` (e.g. `assign`, `backtrack`, `generation`);
  - `message` (human-readable text);
  - `grid` (an independent snapshot);
  - `elapsed_time`;
  - `details` (extra numeric statistics).
- **`make_progress()`** — copies the grid so later solver mutations cannot change
  an event already queued for the GUI.

This module lets the solvers report progress without importing Tkinter or
changing their normal results.

#### `src/ui.py`

The Tkinter desktop application, titled **“KenKen Solver”**.

Main structure:

- **`KenKenApp`** — the main window and controller.
- A left **Canvas** board with colored cages, thick cage borders, target/operator
  labels, and large digits.
- A notebook side panel with two tabs:
  - **Puzzle editor**;
  - **Solve / watch**.
- A **Results** panel and a **Comparison** table.

Puzzle loading:

- auto-discovers `data/puzzles/*.json`;
- loads predefined puzzles;
- loads custom JSON files;
- syncs the size selector with the loaded puzzle.

Board editor:

- click cells to select/deselect;
- choose `+`, `-`, `*`, `/`, or `Single Cell`;
- enter a target;
- **Save Cage**, **Edit Cage**, **Delete Cage**, **Clear all**;
- prevents a cell from belonging to two cages;
- validates connectivity and cage definitions;
- **Use this puzzle**, **Save custom**, **Check solvable**;
- blocks solving until every cell is in exactly one valid cage.

Solve/watch tab:

- algorithm selector;
- seed field (blank = random);
- time-limit field (blank = no limit);
- active preset note;
- **Solve Puzzle** and **Compare All**;
- animation speed: Slow (120 ms), Normal (40 ms), Fast (10 ms), Off (0 ms);
- **Skip** stops the animation but not the solver;
- running solver time, progress message, and statistics;
- live board updates.

Threading model:

- Solving runs in a daemon worker thread so the GUI stays responsive.
- The worker sends `SolverProgress` events and a `_SolveDone` marker through a
  `queue.Queue`.
- Tkinter is only touched by the main thread; `root.after()` polls the queue.
- Backtracking events are decimated on larger boards with a stride
  (`4×4: 1`, `6×6: 3`, `9×9: 30`) so the animation remains usable.
- The final result is shown only after queued events drain, so the board is not
  left in a stale intermediate state.

Result handling:

- verified solutions are drawn on the board and reported as solved;
- failed GA/MA runs are labelled **“best attempt, not a solution”**;
- failed Backtracking runs show the last search state, also explicitly not a
  solution;
- results include time, fitness, stopped reason, and algorithm-specific metrics.

Compare All:

- runs the experiments backend in a background thread for 3 quick trials
  (one-fifth of the normal evaluation budget);
- fills the comparison table with success rate, average time, fitness,
  evaluations, nodes, generations, and restarts;
- uses the selected seed as the base seed.

Known GUI trade-off: `src/ui.py` imports `src.experiments` at module level, which
imports pandas/matplotlib. This makes importing the GUI slow (about 6 seconds,
measured with `python -c "import src.ui"` on the development machine) but keeps
the Compare All code simple.

---

### 6.3 `tests/` — the test suite

#### `tests/__init__.py`

Package marker so tests can import helpers as `tests.helpers`.

#### `tests/conftest.py`

Shared pytest fixtures:

- `puzzle4` — loaded 4×4 puzzle;
- `puzzle6` — loaded 6×6 puzzle;
- `puzzle9` — loaded 9×9 puzzle;
- `unsolvable4` — a constructed 4×4 puzzle with no solution;
- `unsolvable6` — the course 6×6 puzzle with one cage target changed, proven
  unsolvable by the tests.

#### `tests/helpers.py`

Test builders and data:

- known 4×4 and 6×6 solutions;
- `load()`, `cage()`, `single()`, `make_puzzle()`;
- `latin_square()` and `generate_puzzle()` for deterministic generated puzzles;
- `is_permutation_rows()` for representation checks.

#### `tests/test_algorithm_improvements.py`

Tests the “phase 2” algorithm improvements:

- guided mutation targets conflicted cells;
- pruning in hill climbing preserves the same result with fewer evaluations;
- local search never makes fitness worse;
- verification and solver behavior remain correct.

#### `tests/test_algorithms_all.py`

Cross-algorithm integration tests:

- all three algorithms on predefined 4×4/6×6/9×9 puzzles;
- GA/MA on generated custom puzzles with size-scaled budgets;
- 9×9 custom puzzle solved by Backtracking and Memetic;
- the GA 9×9 limitation is marked as an expected failure (`xfail`);
- larger custom puzzles return consistent, verified answers;
- unsolvable 4×4/6×6 puzzles are reported as unsolved;
- same seeds produce the same GA/MA run numbers.

#### `tests/test_backtracking.py`

Focused Backtracking tests:

- solves 4×4, 6×6, and 9×9;
- statistics (nodes, backtracks, checks) are present;
- time/node limits abort honestly;
- `count_solutions()` works and does not mutate the input.

#### `tests/test_custom_puzzles.py`

Custom puzzles behave like ordinary puzzles:

- same `KenKenPuzzle`/`Cage` classes;
- same solvers work;
- save/load round trips;
- supported sizes only;
- invalid data is rejected.

#### `tests/test_experiments.py`

Experiments pipeline tests:

- configuration records seeds, budgets, and parameters;
- GA and Memetic receive equal budgets, generations, and limits;
- quick mode shrinks budgets;
- rows follow the base seed;
- evolutionary runs respect the shared budget;
- solved runs are verified and unsolved runs are not counted;
- experiments are reproducible apart from timing;
- saved CSV/JSON match returned data;
- charts and output folders are created;
- the CLI writes files and rejects invalid puzzles.

#### `tests/test_genetic.py`

GA-specific tests:

- solves the example puzzles for at least some seeds;
- fitness is exactly `1.0` only for a valid solution;
- deterministic with a fixed seed;
- population/row-permutation invariants.

#### `tests/test_independent_checks.py`

Checks that do not trust the solver code:

- a separate cage rule written from scratch;
- brute-force enumeration of small Latin squares;
- cross-checks between `count_solutions()` and the brute-force count.

#### `tests/test_kenken.py`

Puzzle model tests:

- cage arithmetic for all operations;
- row/column/cage rules;
- validation of cells, targets, sizes, and coverage;
- JSON save/load and error cases;
- safe file names and puzzle discovery;
- solving a constructed puzzle.

#### `tests/test_memetic.py`

Memetic-specific tests:

- solves example puzzles for some seeds;
- local search improves or preserves fitness;
- deterministic with a fixed seed;
- no solution is claimed when the returned grid is invalid.

#### `tests/test_metrics.py`

Measurement honesty tests:

- Backtracking metrics (nodes, checks, fitness);
- GA/MA metrics (evaluations, generations, restarts);
- input puzzle is never mutated;
- `solved` requires independent verification;
- `summarize()` and Wilson intervals;
- `reported_but_invalid` counts false solver claims.

#### `tests/test_progress_events.py`

Live-progress tests:

- all three solvers emit the expected event types;
- events carry independent grid snapshots;
- progress callbacks do not change results, histories, or seeds;
- optional callbacks are truly invisible when unused.

#### `tests/test_target_unrestricted.py`

Target-policy tests:

- any integer cage target is structurally valid;
- impossible targets can be created, saved, and loaded;
- solvers simply report no solution for impossible puzzles;
- non-integer target formats are still rejected;
- supported sizes remain 4, 6, and 9.

#### `tests/test_tk_ui.py`

GUI tests:

- application startup and puzzle discovery;
- cage creation and conversion to the backend JSON format;
- every operation and target;
- single-cell cages;
- target and connectivity validation;
- editing/deleting cages;
- solve blocked until the puzzle is complete;
- custom save/load;
- all three algorithms through the GUI;
- Compare All table rendering;
- live solve animation and final result;
- no web framework dependency (no Streamlit);
- GUI launch path and CLI preservation.

At the time of writing, the full suite reports:

```text
381 passed, 1 skipped, 1 xfailed
```

The `xfailed` test is the documented GA 9×9 limitation. GUI tests skip
automatically when no display is available.

---

### 6.4 `data/` — puzzles and saved results

#### `data/puzzles/4x4_easy.json`

A small introductory 4×4 puzzle. It is useful for quick demos and for verifying
that all three algorithms can solve a small instance.

#### `data/puzzles/6x6_medium.json`

The 6×6 example from the course description. This is the main demo puzzle:

- Backtracking solves it reliably;
- Memetic solves it reliably;
- GA solves it with the GUI default seed 2, but can fail on other seeds.

#### `data/puzzles/9x9_hard.json`

The hard 9×9 instance. It demonstrates the difference between exact search and
heuristics:

- Backtracking solves it with MRV and cage pruning;
- GA and Memetic do not solve it within the saved experiment budgets;
- the GUI warns users and recommends Backtracking.

#### `data/puzzles/custom/` (created at runtime)

Not present until the user saves a custom puzzle. The GUI creates this folder on
demand and stores custom JSON files there in exactly the same format as the
predefined puzzles. These files are local user data and are not part of the
source tree.

#### `data/results/.gitkeep`

An empty placeholder that keeps the results folder in Git even when no outputs
exist.

#### `data/results/comparison.csv`

One row per **puzzle + algorithm**, with summary statistics:

- trials, solved runs, success rate and Wilson interval;
- average/median/min/max/std time;
- average time for solved runs;
- average/max/min fitness;
- average evaluations (and evaluations for solved runs);
- average nodes, backtracks, constraint checks;
- average generations and restarts;
- `reported_but_invalid` (solver claimed success but verification failed);
- puzzle name, algorithm, evaluation budget.

#### `data/results/trials.csv`

One row per **individual run**, including seed, solved status, time, fitness,
evaluations/generations, nodes/backtracks/checks, and the stopped reason. This is
the raw evidence behind `comparison.csv`.

#### `data/results/results.json`

A machine-readable record with four top-level keys:

- `environment` — Python version, platform, pandas version, UTC creation time;
- `config` — puzzles, seeds, budgets, parameters, time limit;
- `summary` — the same summarized rows as `comparison.csv`;
- `runs` — every trial row.

It is suitable for reproducibility checks or for generating report tables.

#### `data/results/time_comparison.png`

A grouped bar chart of average solving time for Backtracking, GA, and Memetic on
each puzzle.

#### `data/results/success_rate.png`

A grouped bar chart of success rate per algorithm and puzzle. It makes the
reliability gap between exact search and heuristics immediately visible.

---

## 7. The three algorithms in detail

### 7.1 Backtracking with MRV

**Idea:** build a solution one cell at a time; undo a choice when it leads to a
dead end.

**Why MRV?** Instead of filling cells left-to-right, choose the empty cell with
the fewest remaining candidate values. If a cell has only one candidate, fill it
immediately; if a cell has zero candidates, fail early. This usually reduces the
search tree dramatically.

**Pruning:** `candidate_values()` rejects values that break a row, a column, or
the current cage. `partial_possible()` also rejects a partial cage when its
remaining cells cannot possibly reach the target.

**Strengths:**

- complete: it finds a solution if one exists (given enough time);
- deterministic;
- provides exact node/backtrack/check statistics;
- very strong on the 4×4, 6×6, and even 9×9 course puzzles.

**Weaknesses:**

- worst-case exponential time;
- can be slow on unsolvable or poorly constrained puzzles;
- no “best attempt” concept — it either finds a solution or proves failure
  (or hits a limit).

### 7.2 Genetic Algorithm

**Representation:** each individual is a grid where every row is a permutation of
`1..N`. This automatically satisfies row constraints and keeps mutations valid.

**Fitness:**

```text
satisfied_cages / total_cages  -  column_duplicates / (N*N)
```

A perfect solution has fitness `1.0`. Everything else is below `1.0`; the raw
scale can go negative on very poor grids, while reported metrics clamp
non-solutions to `[0.0001, 0.9999]`.

**Evolution loop:**

1. evaluate the population;
2. keep the best `elitism` individuals;
3. select parents by tournament selection;
4. create children by row-wise uniform crossover;
5. mutate children by swapping values inside rows;
6. guided mutation increases the mutation rate on conflicted rows;
7. restart half the population after `patience` stagnant generations;
8. stop on a perfect solution, generation limit, evaluation budget, or time
   limit.

**Strengths:**

- explores many candidate grids in parallel;
- does not need a complete search tree;
- can find solutions quickly on small instances.

**Weaknesses:**

- no guarantee of finding a solution;
- sensitive to seed and parameters;
- can plateau at a high-fitness but invalid grid;
- the 9×9 search space is too large for the current budget.

### 7.3 Memetic Algorithm

**Idea:** a GA is good at global exploration; hill climbing is good at local
refinement. A memetic algorithm combines both.

**Local search (`hill_climb`):**

- looks at rows that currently contain a conflict;
- considers swaps inside those rows;
- ignores swaps that cannot improve fitness (pruning);
- applies the best improving swap;
- repeats until no improvement or `max_steps`.

**Memetic loop:**

- starts with a population, optionally locally refining each individual;
- runs GA selection/crossover/mutation;
- periodically applies local search to children;
- keeps elitism and restarts.

**Strengths:**

- usually much stronger than plain GA on 4×4 and 6×6;
- reaches valid solutions in very few generations on the medium puzzle;
- still benefits from population diversity.

**Weaknesses:**

- still a heuristic, so no guarantee;
- local search adds evaluation cost;
- can still miss the hard 9×9 instance within the budget.

---

## 8. Metrics, verification, and fairness

### 8.1 Independent verification

The solvers' own return values are not trusted blindly. `run_with_metrics()`
checks the returned grid with `KenKenPuzzle.is_solution()`:

- exactly `N` rows and `N` columns;
- every row is a permutation of `1..N`;
- every column is a permutation of `1..N`;
- every cage satisfies its operation and target.

Only then is `solved=True` and `fitness=1.0` recorded.

### 8.2 Algorithm-specific effort metrics

Backtracking:

- **nodes** — search nodes explored;
- **backtracks** — values removed after a failed branch;
- **constraint checks** — row/column/cage checks performed.

GA / Memetic:

- **evaluations** — fitness evaluations;
- **generations** — generations completed;
- **restarts** — population restarts;
- **local-search moves** — reported in Memetic live-progress events; they are
  not stored in the saved summary metrics.

### 8.3 Fair comparison

- GA and Memetic receive the same evaluation budget, generation limit, and time
  limit.
- They use consecutive seeds (`base_seed`, `base_seed + 1`, ...).
- Backtracking is deterministic, so it is run once per configuration by default.
- `quick=True` divides the evaluation budget by 5 for fast demos.
- Success rates include a Wilson confidence interval, which is more honest than a
  bare percentage with only 3 trials.

### 8.4 Current saved results

From `data/results/comparison.csv` (3 GA/MA trials, seeds 0–2, 1 Backtracking
run, 30-second limit):

| Puzzle | Backtracking | GA | Memetic |
|---|---:|---:|---:|
| 4×4 easy | 1/1 solved | 2/3 solved | 3/3 solved |
| 6×6 medium | 1/1 solved | 1/3 solved | 3/3 solved |
| 9×9 hard | 1/1 solved (10.73 s) | 0/3 solved | 0/3 solved |

The important observation is not that “Backtracking wins” — it uses a different
kind of effort metric. The important observation is the reliability pattern:

- exact search is reliable but can be slow;
- Memetic is strong on medium puzzles;
- GA is the weakest of the three on larger puzzles;
- 9×9 is hard for the heuristic methods within the current budget.

These are honest results, and they are useful material for the report's
discussion and conclusion.

---

## 9. GUI walkthrough

### 9.1 Puzzle tab

- **Size** — 4×4, 6×6, or 9×9.
- **Predefined** — auto-discovered puzzle names.
- **Load** — loads the selected predefined puzzle.
- **Load Custom...** — opens a JSON file.
- The board displays cage colors, thick cage boundaries, target/operator labels,
  and digits.

### 9.2 Puzzle editor tab

1. Choose a grid size and click **New empty grid**.
2. Click cells to select a cage; click again to deselect.
3. Choose the operation and enter the target.
4. **Save Cage** creates or updates the cage.
5. Use the cage list to **Edit Cage**, **Delete Cage**, or **Clear all**.
6. Enter a name and **Save custom** to write a JSON file.
7. **Check solvable** uses `count_solutions()` to report whether a solution
   exists.
8. **Use this puzzle** makes the editor puzzle the active puzzle for solving.

Validation prevents:

- cells outside the grid;
- duplicate cells in one cage;
- disconnected cages;
- cells in two cages;
- non-integer targets;
- incomplete puzzles being solved.

Any integer target is allowed structurally; an impossible target is a valid
puzzle that simply has no solution.

### 9.3 Solve / watch tab

- Choose **Backtracking**, **Genetic Algorithm**, or **Memetic Algorithm**.
- Set a **seed** for reproducibility (blank = random).
- Set a **time limit** in seconds (blank = no limit).
- Read the preset note: population, generations, mutation rate, evaluation
  budget, and a warning for 9×9 heuristics.
- Click **Solve Puzzle**.

While solving:

- the board updates live;
- the solver time updates;
- the message explains the current action;
- statistics show depth/node/value for Backtracking or generation/fitness/
  evaluations/local-search moves/restarts for GA/MA.

Animation:

- **Slow** — 120 ms per update;
- **Normal** — 40 ms;
- **Fast** — 10 ms;
- **Off** — no animation delay;
- **Skip** — stop drawing intermediate updates; the solver continues.

When finished:

- a verified solution is drawn;
- time, fitness, stopped reason, and algorithm-specific metrics are shown;
- a failed heuristic run is explicitly labelled as a **best attempt**, not a
  solution.

### 9.4 Compare All

Runs the experiments backend in quick mode (one-fifth of the normal evaluation
budget) for the current puzzle with 3 trials per algorithm. The comparison table
shows:

- successful runs and success rate;
- average execution time;
- average fitness;
- average evaluations;
- explored nodes (Backtracking);
- generations and restarts (GA/MA).

`N/A` is shown where a metric does not apply.

---

## 10. Data formats

### 10.1 Puzzle JSON

```json
{
  "size": 6,
  "name": "example",
  "cages": [
    {
      "cells": [[0, 0], [0, 1]],
      "operation": "+",
      "target": 11
    },
    {
      "cells": [[0, 2]],
      "operation": "=",
      "target": 3
    }
  ]
}
```

This is an abridged example that shows the format; a real puzzle must cover
every cell.

Rules:

- `size` must be `4`, `6`, or `9`;
- cells are `[row, column]` pairs counted from **0**;
- every cell must appear in exactly one cage;
- a cage must be edge-connected;
- operations are `+`, `-`, `*`, `/`, and `=` (single cell);
- `-` and `/` require exactly two cells;
- any integer target is structurally accepted.

The `name` field is optional metadata and does not affect solving.

### 10.2 Progress event format

```python
SolverProgress(
    event_type="generation",
    message="Generation 18: best fitness 1.0000.",
    grid=[[...], ...],          # independent snapshot
    elapsed_time=0.82,
    details={
        "generation": 18,
        "best_fitness": 1.0,
        "average_fitness": 0.91,
        "evaluations": 5400,
    },
)
```

Event types:

- Backtracking: `start`, `assign`, `backtrack`, `conflict`, `solution_found`,
  `stopped`, `failed`;
- GA/MA: `start`, `generation`, `solution_found`, `stopped`.

### 10.3 Results JSON

```json
{
  "environment": { "python": "...", "platform": "...", "pandas": "...", "created_utc": "..." },
  "config": { "base_seed": 0, "seeds": [0, 1, 2], "puzzles": [ ... ] },
  "summary": [ ... ],
  "runs": [ ... ]
}
```

`summary` contains the aggregated comparison; `runs` contains every trial.

---

## 11. Testing and quality assurance

The test suite is organized by responsibility:

- **model tests** — arithmetic, constraints, validation, JSON;
- **algorithm tests** — each solver's behavior, determinism, limits, and
  statistics;
- **independent checks** — brute-force and separately written cage rules;
- **metrics tests** — honest verification and summary statistics;
- **experiment tests** — fair budgets, seeds, reproducibility, saved files;
- **progress tests** — callbacks do not change normal results;
- **GUI tests** — editor, solving, Compare All, live animation;
- **target-policy tests** — structural validity vs. solvability;
- **cross-algorithm tests** — all three algorithms on predefined and generated
  puzzles.

Run everything with:

```powershell
python -m pytest
```

The suite intentionally includes an `xfail` for the known GA 9×9 limitation. This
keeps the limitation visible instead of hiding it or weakening the assertion
silently.

---

## 12. Known limitations and design decisions

### 12.1 Heuristic reliability

GA and Memetic are not guaranteed to solve every puzzle:

- GA is weakest on 9×9 and on some 6×6 seeds;
- Memetic is strong on 4×4 and 6×6 but can miss 9×9;
- Backtracking is the reliable choice for hard puzzles.

This is expected behavior for heuristics and is documented in the GUI, README,
tests, and report material.

### 12.2 Time limits

- The GUI uses a 30-second default time limit.
- The experiments CLI also uses 30 seconds by default, which lets the 9×9
  Backtracking run finish (~10.7 s on the development machine).
- A run that exceeds the limit is reported as stopped by the limit, not as a
  solution.

### 12.3 GUI startup time

`src/ui.py` imports `src.experiments` at module level, which imports pandas and
matplotlib. Importing the GUI takes about 6 seconds on the development machine
(measured with `python -c "import src.ui"`). A future improvement would be to
lazy-import the experiments backend only when **Compare All** is clicked.

### 12.4 Compare All behavior

Compare All runs 3 quick trials and has no cancel button or live progress. On
9×9 it can take a few minutes because GA/MA may use their full time limit. This is
a UX polish item, not a correctness issue.

### 12.5 Supported sizes

Only 4×4, 6×6, and 9×9 are supported by design:

- backend validation (`SUPPORTED_SIZES`);
- JSON loading/saving;
- GUI size selectors;
- size-class presets selected by `settings_for()`.

Adding 5×5, 7×7, or 8×8 would require changes to backend validation, JSON
handling, the GUI size selectors, puzzle files, and tests; `settings_for()` would
already map the new size to one of the existing preset classes.

### 12.6 Generated result files

`data/results/*.csv` and `*.png` are normally ignored by Git because they are
generated. The shared demo copy force-adds them so another team can inspect the
sample results without running the experiments.

### 12.7 License file

`README.md` says "MIT, see the LICENSE file", but this repository does not
currently include a `LICENSE` file. Add the intended license text before
redistributing or publishing the project.

### 12.8 Report and submission artifacts

This repository contains the working project and its tests. The course
submission also requires the separate written report and presentation materials
(a review of 4–6 papers, diagrams, team details, and a cover sheet). Those are
not generated by the code.

---

## 13. How to extend the project

### 13.1 Add a new puzzle size

1. Add the size to `SUPPORTED_SIZES` in `src/kenken.py`.
2. Update `MIN_SIZE`/`MAX_SIZE` if needed.
3. Check that `settings_for()` maps the new size to a suitable preset; add a
   dedicated preset in `src/settings.py` if the class default is not appropriate.
4. Add the size to `GUI_SIZES` and `PREDEFINED_LABELS` in `src/ui.py`.
5. Add a puzzle JSON and tests.
6. Re-run the experiments and update the saved results.

### 13.2 Add a new algorithm

1. Implement a solver with the existing interface:
   - Backtracking-style: return `bool` and fill the puzzle;
   - evolutionary-style: return `(best, best_fitness, history)`.
2. Accept `stats`, `seed`, `max_evaluations`/`time_limit` as appropriate.
3. Emit optional `on_progress` events if live viewing is desired.
4. Add it to `ALGO_SOLVER` and `ALGO_LABEL` in `src/ui.py`.
5. Add it to `ALGORITHMS`/`_SOLVERS` in `src/experiments.py`.
6. Add tests and compare it in the experiments.

### 13.3 Add a new metric

1. Add the field to `Metrics` in `src/metrics.py`.
2. Populate it in `run_with_metrics()` or `summarize()`.
3. Update `metrics_row()` and the GUI result display if needed.
4. Add a test in `tests/test_metrics.py`.

### 13.4 Add a new UI feature

1. Build the widgets in `_build_ui()`.
2. Keep long-running work off the Tkinter main thread.
3. Send updates through a queue and poll with `root.after()`.
4. Preserve the rule that the final result is shown only after queued events
   drain.
5. Add a GUI regression test in `tests/test_tk_ui.py`.

---

## 14. Course checklist

| Requirement | Where it is implemented |
|---|---|
| KenKen puzzle model and rules | `src/kenken.py` |
| Backtracking solver | `src/backtracking.py` |
| Genetic Algorithm | `src/genetic.py` |
| Memetic Algorithm | `src/memetic.py` |
| User selects the algorithm | `src/ui.py` algorithm selector |
| Puzzle input | predefined JSON + custom editor in `src/ui.py` |
| Solution visualization | board drawing in `src/ui.py` |
| Observe the solving process | live progress events + animated board |
| Time metrics | `src/metrics.py`, GUI timer, experiments |
| Correctness verification | independent `is_solution()` check in `run_with_metrics()` |
| Algorithm comparison | Compare All + `src/experiments.py` |
| Saved results and charts | `data/results/` |
| Reproducibility | seeds, configs, `results.json` |
| Tests | `tests/` |
| Report / papers / diagrams / cover sheet | separate submission work |

---

## 15. Glossary

- **Cage** — a connected group of cells with an arithmetic target.
- **MRV** — Minimum Remaining Values; choose the most constrained cell first.
- **Fitness** — the solver's score; `1.0` means a verified solution, and reported
  non-solutions are clamped to `[0.0001, 0.9999]`.
- **Elitism** — keeping the best individuals unchanged into the next generation.
- **Tournament selection** — pick the best of a small random group as a parent.
- **Crossover** — combine parts of two parents into a child.
- **Mutation** — a small random change that keeps the representation valid.
- **Hill climbing** — repeatedly apply the best local improvement.
- **Memetic algorithm** — evolutionary search combined with local search.
- **Evaluation budget** — maximum number of fitness evaluations.
- **Wilson interval** — a confidence interval for a success proportion.
- **Independent verification** — checking the answer with code separate from the
  solver that produced it.
- **Stopped by** — why a run ended: solved, no solution, generation limit,
  evaluation budget, time limit, or a search limit.

---

## 16. Summary

The project is a complete KenKen solver and algorithm comparison system. Its
value is not only that it can solve puzzles, but that it shows the strengths and
weaknesses of exact search and heuristic search under fair, verified conditions.

The most important ideas to remember:

1. **Backtracking + MRV** is the reliable exact method.
2. **GA** explores a population but can plateau on hard puzzles.
3. **Memetic** adds local search and is much stronger on medium puzzles.
4. **Verification matters** — never call a grid solved until the rules are
   checked independently.
5. **Honest results matter** — a best attempt is still not a solution.
6. **The GUI makes the algorithms visible**, which is exactly what the course
   project asks for.

For the full course submission, the remaining work is the written report and
presentation package, not the solver itself.
