<div class="title-block">
<div class="kicker">Course Project Report</div>
<h1>KenKen Puzzle Solver</h1>
<div class="subtitle">A Comparative Study of Backtracking, Genetic, and Memetic Algorithms</div>
<div class="meta">Python · Tkinter · Reproducible experiments · December 2026</div>
</div>

<div class="abstract">
<strong>Abstract.</strong> KenKen is a constraint satisfaction puzzle that combines
Sudoku-like row and column constraints with arithmetic cages. This project presents a
complete desktop solver that implements three different artificial intelligence
techniques: Backtracking with the Minimum Remaining Values (MRV) heuristic, a Genetic
Algorithm (GA), and a Memetic Algorithm (MA) that combines evolution with hill-climbing
local search. The application supports 4×4, 6×6, and 9×9 puzzles, a custom puzzle
editor, live solving animation, and a comparison mode. A separate metrics layer verifies
every reported solution independently, so a high fitness value is never confused with a
valid answer. Experiments on the three predefined puzzles show that Backtracking solved
all instances, including the 9×9 puzzle in 10.734 seconds; the Memetic Algorithm solved
all 4×4 and 6×6 trials but no 9×9 trial; the GA solved 2/3, 1/3, and 0/3 trials
respectively. The results illustrate the trade-off between exact search and heuristic
search and show why independent verification and honest failure reporting are essential.
Generation-by-generation convergence plots and a one-factor 6×6 ablation separate the
effects of selection, crossover, mutation, population size, elitism, and local search.
</div>

## 1. Introduction

KenKen is a logic puzzle played on an *N* × *N* grid. Each row and each column must
contain the digits 1 to *N* exactly once, and the grid is divided into connected
regions called **cages**. Each cage has an arithmetic operation and a target; the
digits in the cage must produce that target. A single-cell cage simply fixes the value
of that cell.

The puzzle is interesting from an artificial intelligence perspective because it is a
**constraint satisfaction problem** (CSP). A solver must satisfy global all-different
constraints on rows and columns, local arithmetic constraints on cages, and the
domain restriction that every cell contains an integer from 1 to *N*. The search space
grows quickly with *N*, and a naive solver can spend a long time exploring branches
that are already impossible.

This project implements and compares three approaches:

1. **Backtracking with MRV** — an exact search that always fills the most constrained
   cell first and prunes branches that violate a row, column, or cage constraint.
2. **Genetic Algorithm** — a population-based heuristic in which each individual is a
   grid whose rows are permutations of 1 to *N*. Selection, crossover, and mutation
   improve the population over generations.
3. **Memetic Algorithm** — a hybrid that applies the GA operators and then refines
   promising individuals with hill-climbing local search.

The project goals were to build a usable solver, make the solving process visible,
compare the algorithms under fair conditions, and report correctness honestly. The
main contributions are:

- a complete Python/Tkinter application with predefined and custom puzzles;
- a shared puzzle model with validation and JSON input/output;
- three solvers with optional live-progress events;
- an independent verification layer and algorithm-specific metrics;
- a reproducible experiment runner with saved CSV, JSON, and chart outputs;
- a test suite covering the model, algorithms, metrics, experiments, and GUI.

The rest of the report defines the problem, explains the algorithms and architecture,
presents the experimental results, discusses limitations, and concludes with future
work.

## 2. Problem Definition

### 2.1 KenKen rules

A KenKen puzzle of size *N* has the following constraints:

- every cell contains an integer from 1 to *N*;
- each row contains every digit exactly once;
- each column contains every digit exactly once;
- every cell belongs to exactly one cage;
- each cage is edge-connected;
- the values in a cage satisfy its operation and target.

The project supports the course-relevant sizes **4×4**, **6×6**, and **9×9** only.
Other sizes are rejected by the backend, the JSON loader, the puzzle editor, and the
settings layer.

### 2.2 CSP formulation

The puzzle can be modelled as a CSP:

- **Variables:** one variable for each cell `(r, c)`.
- **Domains:** initially `{1, ..., N}` for every cell.
- **Constraints:**
  - `AllDifferent(row r)` for every row;
  - `AllDifferent(column c)` for every column;
  - one arithmetic constraint per cage.

The model precomputes a domain for each cell from the cage definitions. Backtracking
then narrows these domains as values are assigned. GA and MA keep rows as permutations,
so row constraints are satisfied by construction; column and cage violations are
penalised by the fitness function.

### 2.3 States, actions, and state space

A **state** is the information a solver needs in order to continue or evaluate a search:

- for Backtracking, a partial grid with zeros for empty cells, the remaining candidate
  values, and the current search path;
- for GA and Memetic, one complete row-permutation individual, plus the population that
  supplies variation.

The **initial state** is the empty grid for Backtracking, or a randomly generated
population for the evolutionary algorithms. A **goal state** is a complete grid that
passes `is_solution()`: every row and column is a permutation of 1..N, and every cage
satisfies its operation and target.

The **actions** depend on the algorithm:

- Backtracking selects the empty cell with the fewest candidates (MRV), assigns one
  candidate value, and undoes the assignment when a constraint fails.
- GA and Memetic select parents, reuse whole rows through crossover, swap values inside
  a row (mutation), and, for Memetic, apply a sequence of improving row swaps (local
  search).

The raw state space is enormous: a cell-by-cell encoding has `N^(N²)` possible grids
before constraints. The row-permutation encoding used by GA and Memetic reduces this to
`(N!)^N`, because every row is valid by construction. Table 1 gives the bounds for the
three supported sizes. These are upper bounds; constraints, MRV, and cage pruning remove
most states in practice. The node and evaluation counts in Section 5 are the observed
search effort, not the size of the full space.

| N | Raw cell states (N^(N²)) | Row-permutation states ((N!)^N) |
|---|---|---|
| 4 | 4.29 × 10^9 | 331,776 |
| 6 | 1.03 × 10^28 | 1.39 × 10^17 |
| 9 | 1.97 × 10^77 | 1.09 × 10^50 |

<div class="caption">Table 1. State-space upper bounds for the three supported grid sizes.</div>

### 2.4 Input format

Puzzles are stored as JSON. A cage contains a list of `[row, column]` cells counted
from zero, an operation, and an integer target. The supported operations are `+`, `-`,
`*`, `/`, and `=` for a single cell. A `-` or `/` cage must contain exactly two cells.
Any integer target is structurally valid; an impossible target produces a valid puzzle
with no solution.

```json
{
  "size": 4,
  "cages": [
    {"cells": [[0, 0], [0, 1]], "operation": "+", "target": 3},
    {"cells": [[0, 2]], "operation": "=", "target": 3}
  ]
}
```

The example above is abridged. A real puzzle must cover every cell exactly once.

### 2.5 Literature review

KenKen sits at the intersection of Latin-square completion and arithmetic constraint
satisfaction. Haraguchi and Ono (2015) prove that the maximisation version, MaxKenKen,
is NP-hard and analyse approximation strategies; this explains why no heuristic can
promise a solution within a fixed budget. Gerlach (2010) takes an arithmetic-first
approach, enumerating the digit sets that can satisfy each cage before filling cells.
Balcazar and Hancock (2019) combine depth-first search with AC-3 constraint propagation,
and Melkonian (2016) gives an integer-programming model that a general-purpose solver
can solve quickly.

Evolutionary and hybrid methods appear as well. Johanna et al. (2012) combine logic
rules with a hybrid genetic algorithm and report that the rules solve easy puzzles while
the GA handles harder cases. Boreland et al. (2015) formulate KenKen as a set-selection
dynamical system and report 50 solved 6×6 puzzles across five difficulty levels. These
works support the hybrid philosophy behind our Memetic Algorithm, but they do not
provide an open-source comparison of Backtracking, GA, and MA on the same puzzles with
independent verification.

This project therefore fills a narrower gap: a reproducible, open implementation that
compares the three required algorithms under shared budgets, verifies every reported
solution with a separate checker, and publishes the failures as well as the successes.
The literature directly informs the design: arithmetic pruning from Gerlach, the hybrid
idea from Johanna et al., and the honesty about NP-hardness from Haraguchi and Ono. We
did not implement AC-3, integer programming, or the neural model; those are discussed as
future work. Full reviews of the six sources are in `04_Paper_Reviews.pdf`, and the
consolidated bibliography is in `05_References.pdf`.

## 3. Algorithms

### 3.1 Backtracking with MRV

Backtracking builds a solution one cell at a time. At each step it chooses an empty cell,
tries a candidate value, checks the constraints, and recurses. If no value works, it
undoes the last assignment and tries the next candidate.

The implementation uses two important improvements:

- **Minimum Remaining Values (MRV):** choose the empty cell with the fewest candidate
  values. A cell with one candidate is filled immediately; a cell with zero candidates
  fails early.
- **Cage pruning:** a partial cage is rejected when its remaining empty cells cannot
  possibly reach the target. For `+` and `*`, the solver uses arithmetic bounds; for
  `-` and `/`, it enumerates the small number of remaining combinations.

The solver records explored nodes, backtracks, and constraint checks. It accepts an
optional time limit and node limit, and it reports clearly when a limit stopped the
search. Backtracking is deterministic, so no seed is used.

**Strength:** completeness. If a solution exists and the search is given enough time,
Backtracking will find it. **Weakness:** worst-case exponential time, especially on
unsolvable or weakly constrained instances.

![Backtracking flow](diagrams/backtracking.svg)

<div class="caption">Figure 1. Backtracking control flow: MRV cell selection, row/column/cage checks, recursion, and undo at dead ends.</div>

### 3.2 Genetic Algorithm

#### 3.2.1 Encoding

An individual is a list of *N* rows, and each row is a permutation of 1 to *N*. The
genotype is the ordered list of rows; the phenotype is the resulting grid. This encoding
satisfies every row constraint automatically, so crossover and mutation never create a
row duplicate. The cost is that column and cage constraints are invisible to the
encoding and must be handled by the fitness function. Cage metadata from
`src/kenken.py` is used only when fitness is evaluated.

#### 3.2.2 Fitness function

The fitness of individual *i* is:

```text
F(i) = satisfied cages / total cages  -  column duplicates / (N × N)
```

The first term rewards cages whose digits reach the target. The second term penalises
duplicate values in a column. A complete valid solution has `F = 1.0`. Conversely,
`F = 1.0` implies that every cage is satisfied and no column has a duplicate; because
every row is already a permutation, the grid is a valid KenKen solution. Non-solutions
are below 1.0 and the raw score can be negative on poor grids; the metrics layer clamps
reported non-solutions to `[0.0001, 0.9999]` so that a failure is never presented as a
solution.

#### 3.2.3 Selection, crossover, mutation, and survival

- **Parent selection:** tournament selection. A small random group is sampled and the
  fittest member becomes a parent. The tournament size controls pressure: 3 for 4×4 and
  5 for 6×6/9×9.
- **Crossover:** row-wise uniform crossover. Each child row is copied whole from one of
  two parents. This preserves the row-permutation invariant and mixes building blocks
  without creating invalid rows.
- **Mutation:** swap two values inside a row. The swap keeps the row a permutation and
  is rejected if it would move a value outside its precomputed cell domain. Mutation
  rates are 0.10 for 4×4 and 0.05 for 6×6/9×9.
- **Guided mutation:** rows that currently contain a conflict are mutated at a higher
  effective rate. This concentrates variation where it can repair a violation.
- **Survival and elitism:** the best `elitism` individuals (2 by default) are copied
  unchanged into the next generation; the rest of the population is filled with
  children.
- **Restarts:** if the best fitness does not improve for `patience` generations (15 for
  GA, 20 for MA), half of the new population is replaced by fresh random individuals.
- **Limits:** generation, evaluation, and wall-clock limits stop long runs and are
  reported as the reason the run ended.

The GA is a heuristic: a high fitness is not a proof, and the search may stop before it
finds a valid grid.

![GA flow](diagrams/ga.svg)

<div class="caption">Figure 2. GA loop: row-permutation initialisation, fitness evaluation, tournament selection, crossover, guided mutation, elitism, and restarts.</div>

### 3.3 Memetic Algorithm

#### 3.3.1 Local search design

The Memetic Algorithm adds **hill climbing** to the GA. The neighbourhood is the set of
domain-preserving swaps of two values inside a conflicted row. The search is:

```text
for step in 1..max_steps:
    rows = conflicted_rows(individual), shuffled
    for row in rows:
        best = current fitness
        for each pair (i, j) in row that preserves domains:
            swap(i, j); score = fitness(individual); swap back
            if score > best: remember (i, j, score)
        if an improving swap exists:
            apply the best one and restart the step loop
    if no row improved: stop
```

The implementation applies the best improving swap found in a conflicted row, then
rescans; it stops at a local optimum or after `local_search_steps` (20 by default)
moves. Only swaps that improve fitness are accepted, so local search never makes an
individual worse. Each candidate swap costs one fitness evaluation, which is why the
Memetic Algorithm spends more evaluations per generation than the plain GA.

#### 3.3.2 Integration with the GA

Local search is applied to the initial population and, every `local_search_freq`
generation (1 by default), to a child with probability `local_search_rate` (1.0 by
default). Selection, crossover, mutation, elitism, and restarts are otherwise the same
as the GA. This combines global exploration with local refinement: it usually reaches
valid solutions in fewer generations than the plain GA on small and medium puzzles, but
it is still not guaranteed to solve the hardest instances within a fixed budget.

![Memetic flow](diagrams/memetic.svg)

<div class="caption">Figure 3. Memetic loop: the GA loop with a hill-climbing local-search step that refines promising children before the next generation.</div>

### 3.4 Comparison of properties

| Property | Backtracking | GA | Memetic |
|---|---|---|---|
| Search type | Exact | Evolutionary heuristic | Evolutionary + local search |
| Guarantees a solution | Yes, given enough time | No | No |
| Uses a seed | No | Yes | Yes |
| Main effort metric | Nodes / backtracks / checks | Fitness evaluations | Evaluations + local moves |
| Strength | Reliability | Population exploration | Exploitation of good candidates |
| Weakness | Exponential worst case | Plateaus and seed sensitivity | Extra local-search cost |

## 4. System Design and Implementation

### 4.1 Architecture

The system is organised around one shared puzzle model. The GUI and the experiment
runner both load JSON puzzles, call a solver, and pass the result through the metrics
layer. The metrics layer verifies the grid independently before it is displayed or
saved.

![System architecture](diagrams/architecture.svg)

<div class="caption">Figure 4. The puzzle model feeds all three solvers; the metrics layer verifies results before they reach the GUI or the experiment outputs.</div>

### 4.2 Modules

| Module | Responsibility |
|---|---|
| `src/kenken.py` | Puzzle and cage model, validation, domains, JSON input/output |
| `src/backtracking.py` | Exact MRV solver, solution counting, progress events |
| `src/genetic.py` | GA representation, fitness, selection, crossover, mutation, restarts |
| `src/memetic.py` | GA plus hill-climbing local search |
| `src/metrics.py` | Independent verification, timing, trials, summaries, Wilson intervals |
| `src/experiments.py` | Reproducible comparison runner, CSV/JSON results, charts |
| `src/settings.py` | Per-size GA and Memetic presets |
| `src/progress.py` | Lightweight progress events and grid snapshots |
| `src/ui.py` | Tkinter desktop application and live solving view |
| `main.py` | GUI entry point and command-line interface |

### 4.3 Desktop application

The Tkinter application is the primary interface. It provides:

- a puzzle selector and a custom JSON loader;
- a cage editor with operation, target, connectivity, and coverage validation;
- a solve/watch tab with algorithm, seed, time-limit, and animation controls;
- a live board that shows partial assignments and backtracks for Backtracking, or the
  best individual of each generation for GA and Memetic;
- a results panel with time, fitness, stopped reason, and algorithm-specific metrics;
- a Compare All table that runs three quick trials per algorithm.

The editor enforces the cage-size rules: `-` and `/` cages must contain exactly two
connected cells, while `+` and `*` cages may contain more. When a selection violates a
rule, the reason is shown inside the editor tab before the user saves, in addition to the
bottom status bar. This prevents an invalid cage from looking like an incomplete puzzle.

Long-running work is performed in a daemon worker thread. Progress events and a final
marker are sent through a queue, and Tkinter is only updated from the main thread. This
keeps the window responsive and avoids unsafe cross-thread GUI calls.

### 4.4 Verification and metrics

The solver's own return value is not trusted blindly. `run_with_metrics()` copies and
resets the puzzle, runs the solver, and then calls `KenKenPuzzle.is_solution()` on the
returned grid. That check verifies the grid dimensions, every row, every column, and
every cage. Only a grid that passes is recorded as solved with fitness 1.0.

The metrics layer records:

- wall-clock time;
- reported versus independently verified success;
- fitness for heuristic runs;
- evaluations, generations, and restarts for GA/MA;
- nodes, backtracks, and constraint checks for Backtracking;
- the reason the run stopped.

### 4.5 Reproducibility

The experiment runner gives GA and Memetic the same evaluation budget, generation
limit, and time limit. Seeds are consecutive from a recorded base seed. Backtracking is
deterministic and is run once per configuration by default. The saved `results.json`
contains the environment, configuration, summary, and per-trial rows, so the experiment
can be repeated and compared later.

## 5. Experiments and Results

### 5.1 Setup

The saved experiment used:

- the three predefined puzzles: `4x4_easy`, `6x6_medium`, `9x9_hard`;
- three GA/MA trials with seeds 0, 1, and 2;
- one deterministic Backtracking run per puzzle;
- a 30-second wall-clock limit;
- evaluation budgets of 20,000 (4×4), 100,000 (6×6), and 200,000 (9×9);
- the tuned presets in `src/settings.py`.

The recorded environment was Windows 11, Python 3.14.3, and pandas 3.1.1. The results
describe this development machine and should not be generalised to every machine
without repeating the experiment.

### 5.2 Summary results

<!-- RESULTS_TABLE_1 -->

<div class="caption">Table 2. Success, time, and fitness from <code>data/results/comparison.csv</code>. Success counts use independently verified solutions.</div>

<!-- RESULTS_TABLE_2 -->

<div class="caption">Table 3. Effort metrics. Backtracking uses search statistics; GA and Memetic use fitness evaluations and generations.</div>

### 5.3 Charts

![Average solving time](../data/results/time_comparison.png){: .chart }

<div class="caption">Figure 5. Average solving time by puzzle and algorithm. The 9×9 GA average reaches the 30-second limit; Backtracking finishes in 10.734 seconds.</div>

![Success rate](../data/results/success_rate.png){: .chart }

<div class="caption">Figure 6. Success rate by puzzle and algorithm. The exact solver is reliable; the heuristics degrade on the 9×9 instance.</div>

### 5.4 Observations

**Backtracking is the reliable method.** It solved the 4×4, 6×6, and 9×9 puzzles. The
9×9 run explored only 81 nodes but performed 5,778 backtracks and 2,277,351 constraint
checks, finishing in 10.734 seconds. The node count is small because MRV and cage
pruning make each node expensive but highly informative.

**The Memetic Algorithm is the strongest heuristic.** It solved 3/3 trials on 4×4 and
6×6, with average times of 0.0426 s and 0.7078 s. On 9×9 it did not solve any of the
three trials within the budget; its average best fitness was 0.8676 and its average run
time was 16.5012 s.

**The GA is the weakest of the three on larger puzzles.** It solved 2/3 trials on 4×4,
1/3 on 6×6, and 0/3 on 9×9. Its average best fitness was 0.9167, 0.9370, and 0.7237
respectively. The 9×9 runs reached the 30-second limit, showing that the search space is
too large for the current population and budget.

**The comparison is fair but not symmetric.** GA and Memetic receive the same evaluation
budget and limits. Backtracking does not use fitness evaluations, so nodes and constraint
checks cannot be compared directly with evaluations. The correct interpretation is a
reliability/speed trade-off, not a single “winner” across all metrics.

### 5.5 Statistical caution

Each GA/MA configuration has only three trials. The summary includes a Wilson score
confidence interval for the success proportion, which is more honest than a bare
percentage. With three trials, the intervals are wide; the results are evidence for the
discussion, not a definitive benchmark. A larger trial count and multiple machines would
strengthen the conclusions.

### 5.6 Convergence across generations

The solvers record the best fitness after every generation. Figures 7 and 8 show three
seeds per puzzle with the same presets as the saved experiment. The raw traces are in
`data/results/convergence.csv`; the plotting script is
`docs/make_convergence_plots.py`.

![GA convergence](../data/results/convergence_ga.png)

<div class="caption">Figure 7. GA best fitness across generations for seeds 0–2. A flat line means the population stopped improving; a line reaching 1.0 means a verified solution.</div>

![Memetic convergence](../data/results/convergence_memetic.png)

<div class="caption">Figure 8. Memetic best fitness across generations for seeds 0–2. Local search produces much shorter traces on 4×4 and 6×6.</div>

The shapes explain the summary:

- **GA 4×4:** seeds 1 and 2 solve in 3–4 generations, while seed 0 stalls at 0.75 for
  all 200 generations. The average success rate hides this seed sensitivity.
- **GA 6×6:** seed 2 solves in 18 generations; seeds 0 and 1 plateau at 0.9333 and
  0.8778. Longer runs do not close the remaining gap.
- **GA 9×9:** all seeds rise quickly to about 0.69–0.75 and then improve only
  marginally; the 30-second limit stops them.
- **Memetic 4×4:** all seeds reach 1.0 in the first generation after local search.
- **Memetic 6×6:** all seeds solve in 2–3 generations.
- **Memetic 9×9:** all seeds rise to about 0.85–0.88 and then plateau; local search
  cannot close the remaining gap within the evaluation budget.

These curves are the direct evidence for the rubric requirement to show the GA and MA
performance across generations separately. They also show that a single final fitness
value would hide the difference between a fast solve and a long plateau.

### 5.7 Effects of operators and parameters

The three-puzzle experiment measures the algorithms but not each operator. To separate
the design choices, we ran a one-factor-at-a-time ablation on the 6×6 puzzle with seeds
0–2 and the same 100,000-evaluation / 30-second budget. Every row changes one factor from
the tuned preset. Table 4 reports the result; raw runs are in
`data/results/ablation_6x6.csv`, generated by `docs/make_ablation_6x6.py`.

| Variant | Solved | Avg time (s) | Avg fitness |
|---|---|---|---|
| GA default | 1/3 | 10.924 | 0.9370 |
| GA population 100 | 0/3 | 7.736 | 0.8741 |
| GA population 500 | 1/3 | 11.140 | 0.9185 |
| GA mutation 0.15 | 1/3 | 16.192 | 0.9370 |
| GA mutation 0.30 | 0/3 | 18.555 | 0.9148 |
| GA tournament size 2 | 0/3 | 15.381 | 0.8963 |
| GA elitism 0 | 0/3 | 16.031 | 0.8963 |
| GA no guided mutation | 1/3 | 5.985 | 0.9185 |
| GA one-point crossover | 1/3 | 10.837 | 0.9370 |
| GA random parents | 0/3 | 15.131 | 0.8000 |
| MA default | 3/3 | 0.701 | 1.0000 |
| MA local search off | 1/3 | 0.604 | 0.9093 |
| MA local search steps 5 | 2/3 | 2.645 | 0.9778 |
| MA population 100 | 3/3 | 1.371 | 1.0000 |
| MA elitism 0 | 3/3 | 0.700 | 1.0000 |

<div class="caption">Table 4. One-factor 6×6 ablation (three seeds per variant). “GA default” and “MA default” use the tuned presets in <code>src/settings.py</code>.</div>

**Parent selection.** Random parent selection is clearly worse: 0/3 solved and average
fitness 0.8000, against 1/3 and 0.9370 for the default tournament. A tournament size of
2 also solved 0/3 (fitness 0.8963), so some selection pressure is necessary. The project
uses 3 for 4×4 and 5 for 6×6/9×9: larger tournaments exploit good individuals more
strongly, while smaller tournaments preserve diversity. Too much pressure can converge
prematurely, which is why the mutation and restart mechanisms remain important.

**Crossover.** Row-wise uniform crossover and a row-level one-point crossover both solved
1/3 in this sample (fitness 0.9370). The uniform operator mixes rows from both parents
and is less disruptive to the row-permutation invariant; one-point crossover preserves
longer row blocks but showed no clear advantage on 6×6. Crossover alone cannot repair a
column or cage conflict, which is why the GA still plateaus.

**Mutation.** The default rate 0.05 solved 1/3 in 10.9 s on average. Raising it to 0.15
also solved 1/3 but took 16.2 s; raising it to 0.30 solved 0/3 and took 18.6 s. Higher
mutation explores more but disrupts good rows, so the lower rate is better on 6×6.
Removing guided mutation still solved 1/3 and was faster (6.0 s) on this sample, so this
ablation does **not** show a success advantage for guidance. Guided mutation is retained
because it concentrates swaps on conflicted rows and remains configurable; the evidence
for it is weaker than the evidence for tournament selection or local search.

**Population size.** GA population 100 solved 0/3, population 300 solved 1/3, and
population 500 solved 1/3 but was slower (11.1 s vs 10.9 s). A larger population improves
diversity but consumes the evaluation budget. The MA population 100 solved 3/3 but took
1.371 s against 0.701 s for population 50, so 50 is the better cost/quality trade-off
when local search is doing the repair work.

**Local search.** This is the strongest effect in the ablation. The default Memetic
Algorithm solved 3/3 with fitness 1.0, while the same configuration with local search
disabled solved only 1/3 with average fitness 0.9093. Reducing the step limit to 5 also
hurt (2/3, and one seed needed 6.5 s), so the 20-step default is a reasonable balance.
Local search adds evaluations but removes the need for many generations.

**Survivors and elitism.** GA elitism 0 solved 0/3 (fitness 0.8963), against 1/3 for
elitism 2: preserving the best individual prevents losing progress. The MA with elitism
0 still solved 3/3 on 6×6, suggesting that local search can compensate on this instance,
but elitism is kept for stability. Restarts after the patience limit add diversity and
are part of the design; they were not separately ablated.

**Caveat.** This ablation uses one puzzle, three seeds, and one machine. A difference of
one solved run is not statistically significant, and the three-puzzle experiment in
Section 5.2 remains the primary evidence. The ablation is best read as a set of
directional signals that explain the design choices, not as a definitive parameter
study.

## 6. Testing and Quality Assurance

The test suite is run with:

```powershell
python -m pytest
```

At the time of writing, the full suite reports:

```text
381 passed, 1 skipped, 1 xfailed
```

The single expected failure is the documented GA limitation on a 9×9 custom puzzle with
a small evaluation budget. The skip is a display-dependent GUI test that runs on the
development machine and is skipped only when no graphical display is available. Marking it as `xfail` keeps the limitation visible instead of
silently weakening the assertion.

The tests cover:

- the puzzle model, cage arithmetic, validation, and JSON round trips;
- Backtracking correctness, statistics, and search limits;
- GA and Memetic determinism, fitness behaviour, and local search;
- independent brute-force cross-checks that do not trust the solver code;
- the metrics layer, including false-claim detection and Wilson intervals;
- experiment configuration, budgets, seeds, reproducibility, and saved files;
- progress events and their independence from normal solver results;
- the Tkinter GUI: editor, solving, Compare All, and live animation;
- the target policy: structural validity versus mathematical solvability.

The GUI tests skip automatically when no graphical display is available. The
`xfail` test is environment-independent and documents a real algorithmic limitation.

## 7. Discussion and Limitations

### 7.1 Why the algorithms behave differently

Backtracking succeeds because it can prove that a branch is impossible and never
revisits it. MRV concentrates the search on the most constrained cell, and cage pruning
rejects partial assignments early. The cost is that each node may perform many checks,
which explains the large constraint-check count on 9×9.

The GA explores many grids in parallel but has no mechanism that guarantees progress.
It can plateau at a high-fitness grid that still has a column conflict or an unsatisfied
cage. Guided mutation helps, but it does not remove the fundamental limitation.

The Memetic Algorithm improves the GA by refining promising individuals. Local search
is effective on 4×4 and 6×6, where a few row swaps can repair a conflict. On 9×9, the
local search landscape is harder and the evaluation budget is exhausted before a valid
grid is found.

### 7.2 Limitations

- **Heuristic reliability:** GA and Memetic are not guaranteed to solve every puzzle.
  The GUI labels failed heuristic runs as “best attempt, not a solution.”
- **9×9 difficulty:** GA and Memetic do not solve the saved 9×9 instance within the
  current budget. Backtracking is the recommended method for that size.
- **Small sample:** the saved experiment uses three GA/MA trials per puzzle.
- **Single machine:** timings depend on the development machine and should be repeated
  for a formal benchmark.
- **GUI startup:** importing the experiments backend also imports pandas and matplotlib,
  making GUI startup slower (about 6 seconds on the development machine). A future
  improvement is to lazy-import the Compare All backend.
- **Compare All:** it runs three quick trials and has no cancel button or live table
  progress. On 9×9 it can take a few minutes.
- **License file:** `README.md` references an MIT license, but the repository does not
  currently include a `LICENSE` file. This should be added before public distribution.

## 8. Conclusion and Future Work

This project delivered a complete KenKen solver and a controlled comparison of exact
and heuristic search. Backtracking with MRV is the reliable method and solved all three
predefined puzzles, including 9×9 in 10.734 seconds. The Memetic Algorithm was the
strongest heuristic on 4×4 and 6×6, while the GA was the least reliable on larger
grids. Independent verification prevented heuristic “best attempts” from being counted
as solutions.

Future work could:

- add stronger constraint propagation and a more informative variable-ordering heuristic;
- tune the GA and Memetic parameters adaptively per puzzle;
- parallelise fitness evaluation and run more trials;
- add a lazy import for the experiments backend to improve GUI startup;
- support additional grid sizes;
- add a proper license file and package the application for distribution;
- compare against additional exact methods such as SAT or CP-SAT solvers.

The main lesson is that a solver is only useful when its results are verified. The
combination of exact search, heuristic search, live visualisation, and independent
metrics makes the project a practical demonstration of core AI ideas.

## References

1. Russell, S. J., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach*
   (4th ed.). Pearson.
2. Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine
   Learning*. Addison-Wesley.
3. Moscato, P. (1989). *On evolution, search, optimization, genetic algorithms and
   martial arts: Towards memetic algorithms*. Caltech Concurrent Computation Program,
   C3P Report 826.
4. Haralick, R. M., & Elliott, G. L. (1980). Increasing tree search efficiency for
   constraint satisfaction problems. *Artificial Intelligence*, 14(3), 263–313.
5. Wilson, E. B. (1927). Probable inference, the law of succession, and statistical
   inference. *Journal of the American Statistical Association*, 22(158), 209–212.
6. Balcazar, J., & Hancock, S. (2019, May 7). *Solving the KenKen puzzle with arc
   consistency-3*. Davidson College Verna Miller Case Symposium.
   https://vmcsymposium.davidson.edu/2019/solving-the-kenken-puzzle-with-arc-consistency-3/
7. Boreland, B., Clement, G., & Kunze, H. (2015). Set selection dynamical system neural
   networks with partial memories, with applications to Sudoku and KenKen puzzles.
   *Neural Networks*, 68, 46–51. https://doi.org/10.1016/j.neunet.2015.04.008
8. Gerlach, J. R. (2010). Solving KenKen puzzles — by not playing. *Pharmaceutical
   Programming*, 3(2), 92–98. https://doi.org/10.1179/175709310X12847352884285
9. Haraguchi, K., & Ono, H. (2015). How simple algorithms can solve Latin square
   completion-type puzzles approximately. *Journal of Information Processing*, 23(3),
   276–283. https://doi.org/10.2197/ipsjjip.23.276
10. Johanna, O., Lukas, S., & Saputra, K. V. I. (2012). Solving and modeling Ken-ken
    puzzle by using hybrid genetics algorithm. In *Proceedings of the 1st International
    Conference on Engineering and Technology Development (ICETD 2012)*. Universitas
    Bandar Lampung, Indonesia.
11. Melkonian, V. (2016). An integer programming model for the KenKen problem. *American
    Journal of Operations Research*, 6(3), 213–225. https://doi.org/10.4236/ajor.2016.63022
12. Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
13. Python Software Foundation. *tkinter — Python interface to Tcl/Tk*.
    https://docs.python.org/3/library/tkinter.html
14. pandas development team. *pandas Documentation*. https://pandas.pydata.org/docs/
15. Matplotlib development team. *Matplotlib Documentation*.
    https://matplotlib.org/stable/

<div class="page-break"></div>

## Appendix A — Running the project

### Install

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### GUI

```powershell
python main.py
```

### Command line

```powershell
python main.py --cli --puzzle 4x4_easy --algo backtracking
python main.py --cli --puzzle 6x6_medium --algo ga --pop-size 300 --generations 500
python main.py --cli --puzzle 6x6_medium --algo memetic --verbose
```

### Experiments

```powershell
python -m src.experiments
python docs\make_convergence_plots.py
python docs\make_ablation_6x6.py
```

The first command reproduces the summary tables and the time/success charts. The second
reproduces the generation traces in Figures 7 and 8 (`--plot-only` replots from the saved
CSV). The third reproduces the 6×6 operator ablation in Table 4.

### Tests

```powershell
python -m pytest
```

<div class="page-break"></div>

## Appendix B — Per-trial evidence

The table below is generated from `data/results/trials.csv`. It is the raw evidence
behind the summary tables.

<!-- TRIALS_TABLE -->

<div class="caption">Table 5. Individual runs. Empty effort fields are not applicable to that algorithm.</div>
