<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>Paper Reviews</h1>
<div class="subtitle">Six works on KenKen, Latin-square puzzles, exact search, and heuristic optimisation</div>
<div class="meta">Prepared for the KenKen Puzzle Solver project · December 2026</div>
</div>

<div class="callout">
<strong>Scope and honesty note.</strong> This document reviews six sources that directly
informed the project. Five are peer-reviewed journal or conference publications. The
sixth (Balcazar &amp; Hancock, 2019) is a public undergraduate research-symposium
presentation, not a peer-reviewed article, and is labelled accordingly. The review
reports what each source claims, not what this project independently reproduced. Where
a public abstract does not give numerical results, the review says so instead of
inventing them.
</div>



## Why these papers?

The project compares an exact solver (Backtracking with MRV) with two population-based
heuristics (a Genetic Algorithm and a Memetic Algorithm). The review therefore covers:

- **cage-set reasoning** — Gerlach's exact, arithmetic-first approach;
- **hybrid evolutionary search** — Johanna et al.'s rule-based + GA pipeline;
- **neurodynamic search** — Boreland et al.'s Hopfield-style solver;
- **theory of hardness and approximation** — Haraguchi and Ono's analysis of MaxKenKen;
- **mathematical programming** — Melkonian's integer-programming model;
- **constraint propagation** — Balcazar and Hancock's DFS + AC-3 solver.

The selection is deliberately mixed: two papers are primarily theoretical, two are
applied solver designs, one is a modelling paper, and one is a small empirical study.
This gives a more useful picture than six papers that all use the same method.

## Summary

| # | Work | Main method | Venue type | Evidence strength | Main lesson for this project |
|---|---|---|---|---|---|
| 1 | Gerlach (2010) | Cage-set enumeration in SAS | Practitioner journal | Medium | Arithmetic structure can prune before search begins |
| 2 | Johanna et al. (2012) | Rule-based search + hybrid GA | Peer-reviewed conference | Medium | Hybrid pipelines outperform a single heuristic |
| 3 | Boreland et al. (2015) | Neural network with partial memories | Peer-reviewed journal | High | Heuristics can solve KenKen but need tuning and verification |
| 4 | Haraguchi & Ono (2015) | Approximation algorithms for MaxKenKen | Peer-reviewed journal | High | KenKen is NP-hard; guarantees are limited |
| 5 | Melkonian (2016) | Integer programming with AMPL/Gurobi | Peer-reviewed journal | High | Exact solvers can be very fast with strong engines |
| 6 | Balcazar & Hancock (2019) | DFS + AC-3 constraint propagation | Undergraduate symposium | Low–Medium | Propagation reduces the search tree |

## 1. Gerlach (2010) — Solving KenKen by not playing

**Citation.** Gerlach, J. R. (2010). Solving KenKen puzzles — by not playing.
*Pharmaceutical Programming, 3*(2), 92–98.
https://doi.org/10.1179/175709310X12847352884285

**Problem and method.** Gerlach treats KenKen as a problem of identifying the viable
sets of digits for each cage before filling the grid. Instead of guessing values cell
by cell, the SAS implementation enumerates the digit combinations that can satisfy each
cage's operation and target, then searches for the combination of cage-specific sets
that is consistent with row and column uniqueness. The title's "by not playing" refers
to this shift from play-style trial and error to arithmetic enumeration.

**What the paper reports.** The paper presents a complete SAS solution and argues that
obtaining the viable sets up front removes a large amount of blind search. It is a
practitioner paper: the emphasis is on how to implement the method in SAS, not on a
controlled benchmark against other solvers.

**Strengths.**

- It exploits the arithmetic structure of KenKen, which is the feature that separates
  KenKen from Sudoku.
- Cage-set enumeration can detect impossible cages immediately.
- The approach is explainable: each candidate set has a clear mathematical meaning.

**Limitations.**

- The evaluation is a worked solution rather than a benchmark with repeated trials,
  varied puzzle sizes, or statistical analysis.
- SAS is proprietary, and the paper does not provide an open-source implementation or
  dataset.
- Enumerating all cage sets can grow quickly for large cages and large targets; the
  paper does not analyse this cost in detail.
- It is not a general CSP framework, so it is difficult to compare directly with
  backtracking, GA, or Memetic on the same metrics.

**Relevance to this project.** This is the conceptual ancestor of the domain
precomputation in `src/kenken.py`. The project computes candidate values per cell from
the cages and rejects partial cages whose remaining cells cannot reach the target. A
stronger version of Gerlach's idea would enumerate complete cage combinations and use
them as constraints during Backtracking. That remains a promising extension.

**What we adopted / did not adopt.** We adopted arithmetic-first pruning. We did not
adopt full cage-set enumeration because the current solver already solves the target
sizes quickly with MRV and partial-cage bounds, and adding full enumeration would
increase implementation complexity without a demonstrated need on the saved puzzles.

**Evidence strength: Medium.** Useful and directly relevant, but a practitioner report
with limited comparative evidence.

## 2. Johanna, Lukas, and Saputra (2012) — Hybrid genetic algorithm

**Citation.** Johanna, O., Lukas, S., & Saputra, K. V. I. (2012). Solving and modeling
Ken-ken puzzle by using hybrid genetics algorithm. In *Proceedings of the 1st
International Conference on Engineering and Technology Development (ICETD 2012)*.
Universitas Bandar Lampung, Indonesia.

**Problem and method.** The authors build a solver that first applies logic rules
(single square, naked pair, naked triple, hidden single, killer combination, X-wing)
and falls back to a hybrid genetic algorithm when the rules stall. A chromosome is
divided into segments representing rows or columns of unsolved cells; the GA uses
N-segment crossover and exchange mutation. Fitness is based on the number of solved
genes, with a value of 1 for a solved gene and 0 otherwise.

**What the paper reports.** The experiments use 5×5, 7×7, and 9×9 puzzles at easy,
medium, hard, and expert difficulty, with ten puzzles per category. The reported
rule-based success rates are 100%, 80%, 50%, and 0% for 5×5 (easy to expert) and 100%,
60%, 0%, and 0% for 7×7. The hybrid GA is used for the remaining puzzles and is
reported to solve them. The authors also report that puzzle size and difficulty affect
completion time, and an F-test is used to argue that average time per cell is
independent of size for a fixed difficulty.

**Strengths.**

- The hybrid design is practical: cheap logic rules handle easy puzzles, and the GA is
  reserved for hard cases.
- The puzzle suite is more realistic than a single hand-picked example.
- The paper reports negative cases (rule-based search alone fails on hard/expert
  puzzles) instead of hiding them.

**Limitations.**

- The fitness function is coarse: it counts solved genes but does not reward partial
  progress within a cage or penalise column conflicts smoothly. This can leave the GA
  with little gradient on hard instances.
- There is no comparison with an exact solver such as backtracking or integer
  programming, so the hybrid's advantage is not isolated.
- The statistical analysis is limited, and the paper does not provide code or data for
  reproduction.
- It is a conference paper with a short methods section; several implementation details
  are missing.

**Relevance to this project.** The paper supports the project's decision to combine
global search with local refinement. Our Memetic Algorithm is a different hybrid: it
uses a row-permutation representation, a continuous fitness score, and hill-climbing
local search. The paper also suggests a direction we did not implement: rule-based
preprocessing before the evolutionary stage.

**What we adopted / did not adopt.** We adopted the hybrid philosophy and the use of
domain knowledge. We did not adopt the solved-gene fitness or the segment chromosome,
because row-permutation individuals satisfy row constraints by construction and give a
smoother search landscape.

**Evidence strength: Medium.** Peer-reviewed and applied, but limited reproducibility
and no exact baseline.

## 3. Boreland, Clement, and Kunze (2015) — Neural networks with partial memories

**Citation.** Boreland, B., Clement, G., & Kunze, H. (2015). Set selection dynamical
system neural networks with partial memories, with applications to Sudoku and KenKen
puzzles. *Neural Networks, 68*, 46–51.
https://doi.org/10.1016/j.neunet.2015.04.008

**Problem and method.** The authors formulate KenKen as a set-selection problem with
partial memories. Each cell-digit pair is a neuron; row, column, and cage constraints
become subsets that must contain exactly one selected element. A system of ordinary
differential equations evolves the neuron states, and threshold decisions fix digits
during the run. The paper proves an equivalence between feasible equilibria of the
network and answer sets of the set-selection problem, then applies the model to Sudoku
and KenKen.

**What the paper reports.** The KenKen experiment uses 50 6×6 puzzles: ten at each of
five difficulty levels (easiest, easy, medium, hard, expert). All 50 are reported as
solved. The mean numbers of iterations are 261, 281, 359, 364, and 413 respectively,
and the authors conclude that iteration count is strongly related to puzzle difficulty.
They also demonstrate a 9×9 example and a variant with unspecified operations.

**Strengths.**

- The theoretical result is substantive: it connects a continuous dynamical system to
  a discrete set-selection problem.
- The empirical study uses 50 puzzles across five difficulty levels, not one example.
- The iteration count is a useful difficulty signal and is reported honestly as a
  relationship, not a proof.
- The method handles a no-operation variant that is harder than standard KenKen.

**Limitations.**

- The solver requires threshold tuning (`Ton` and `Toff`) and may converge to
  infeasible equilibria; the authors restart when that happens.
- The 50-puzzle benchmark is 6×6 only. The 9×9 evidence is illustrative, not a
  controlled trial.
- There is no wall-clock comparison with backtracking, GA, or integer programming.
- The continuous ODE approach is more complex to implement and explain than a
  population-based GA.

**Relevance to this project.** The paper is a reminder that KenKen can be attacked
with methods very different from tree search or evolutionary computation. It also
supports using iteration counts or evaluations as a difficulty proxy, which is related
to our `avg_evaluations` and `avg_generations` metrics. We did not adopt the neural
approach because it would add a numerical ODE dependency and threshold-tuning burden
without a clear advantage on the target puzzles.

**Evidence strength: High.** Peer-reviewed journal, a formal result, and a 50-puzzle
experiment.

## 4. Haraguchi and Ono (2015) — Hardness and approximation

**Citation.** Haraguchi, K., & Ono, H. (2015). How simple algorithms can solve Latin
square completion-type puzzles approximately. *Journal of Information Processing,
23*(3), 276–283. https://doi.org/10.2197/ipsjjip.23.276

**Problem and method.** The paper studies Latin-square completion puzzles (Sudoku,
Futoshiki, and KenKen) as maximisation problems: fill as many cells as possible while
respecting the puzzle's constraints. It defines MaxKenKen, proves that it is NP-hard,
and analyses three generic approximation strategies: greedy assignment, matching, and
local search.

**What the paper reports.** MaxKenKen is NP-hard because it contains a hard block-sum
problem as a special case. For a maximum cage size Δ, any blocked greedy solution is a
1/(2+Δ)-approximate solution. A matching-based algorithm gives a 1/2-approximation when
every block lies within one row or one column. The paper also gives approximation
ratios for MaxSudoku and MaxFutoshiki, and shows that some bounds are tight. Local
search is analysed for the general Latin-square completion problem, but the paper does
not claim a general local-search guarantee for MaxKenKen.

**Strengths.**

- It provides a formal complexity result, not just empirical timings.
- The approximation ratios explain why simple greedy methods can be far from optimal
  when cages are large.
- It unifies KenKen with Sudoku and Futoshiki, which helps position the project in the
  wider puzzle literature.

**Limitations.**

- The paper studies a maximisation version (fill as many cells as possible), not the
  exact-solution version that our solver targets.
- Approximation ratios are worst-case bounds and can be weak for large cages.
- There is no implementation or benchmark of the algorithms on a standard KenKen
  dataset.
- The matching algorithm does not apply to general cages that cross row and column
  boundaries.

**Relevance to this project.** The NP-hardness result justifies the project's decision
to report heuristic failures honestly. It also explains why Backtracking can be
exponential in the worst case even though it solves the saved 9×9 puzzle quickly.
The approximation perspective suggests a future feature: when an exact solution is not
found within the budget, return a verified partial grid with a quality guarantee
instead of only a fitness score.

**Evidence strength: High.** Peer-reviewed journal with formal theorems.

## 5. Melkonian (2016) — Integer programming model

**Citation.** Melkonian, V. (2016). An integer programming model for the KenKen
problem. *American Journal of Operations Research, 6*(3), 213–225.
https://doi.org/10.4236/ajor.2016.63022

**Problem and method.** Melkonian builds an integer linear program for KenKen. Binary
variables `x[i,j,k]` indicate whether cell `(i,j)` contains digit `k`, and integer
variables `y[i,j]` hold the digit value. The model enforces one digit per cell and
Latin-square row/column constraints. Sum constraints are linear; difference and ratio
constraints use auxiliary binary variables and big-M formulations; product constraints
are linearised using prime factorisations of the target. The model is implemented in
AMPL and solved with Gurobi on the NEOS server.

**What the paper reports.** The 9×9 example is solved in under one second by Gurobi.
The author notes that the LP relaxation is not always integral and lists open questions
about objective functions and cutting planes. The paper is also presented as a teaching
example for integer-programming techniques.

**Strengths.**

- The model is exact: a feasible solution is a valid KenKen solution.
- The prime-factorisation trick for product cages is elegant and avoids non-linear
  constraints.
- The computational result is striking: a general-purpose MIP solver solves a 9×9
  instance in under a second.
- The model is reusable and clearly explained.

**Limitations.**

- It depends on AMPL and a commercial solver (Gurobi); the paper does not provide an
  open-source implementation.
- The model has O(n³) binary variables and many auxiliary constraints, so memory and
  model-building time grow quickly with size.
- The evaluation is a single 9×9 example, not a benchmark across sizes and
  difficulties.
- There is no comparison with specialised CSP or backtracking solvers.

**Relevance to this project.** The paper shows that exact solution is not synonymous
with slow search: a strong mathematical model plus a modern solver can be extremely
fast. Our Backtracking solver is dependency-free and interactive, which is a different
design goal. A future version could use an ILP or CP-SAT backend for hard instances
while keeping the current solver for live visualisation.

**Evidence strength: High.** Peer-reviewed journal, formal model, and a concrete
computational result.

## 6. Balcazar and Hancock (2019) — DFS with AC-3

**Citation.** Balcazar, J., & Hancock, S. (2019, May 7). *Solving the KenKen puzzle
with arc consistency-3*. Davidson College Verna Miller Case Symposium.
https://vmcsymposium.davidson.edu/2019/solving-the-kenken-puzzle-with-arc-consistency-3/

**Problem and method.** The authors model KenKen as a constraint satisfaction problem
and combine depth-first search with the AC-3 arc-consistency algorithm. They vary the
board size and the number of valid operators to study how these factors affect search
complexity, with the stated goal of expanding as few nodes as possible.

**What the paper reports.** The public abstract describes the DFS + AC-3 design and the
experimental variables (board size and operator variety). It does not publish detailed
numeric tables in the abstract, so this review does not attribute specific node counts
or timings to the work. The contribution is the direct combination of AC-3 with DFS
for KenKen and the educational framing of the puzzle as a CSP.

**Strengths.**

- AC-3 is a principled way to prune domains before and during search.
- The CSP framing matches the way this project models KenKen.
- The experiment explicitly studies board size and operator variety, two factors that
  matter in practice.

**Limitations.**

- It is an undergraduate symposium presentation, not a peer-reviewed journal article.
- The public page gives limited methodological detail, code, or data.
- There is no comparison with evolutionary or mathematical-programming approaches.
- AC-3 alone is not a complete solver; it must be combined with search, and the
  worst-case cost can still be exponential.

**Relevance to this project.** AC-3 is the most natural next improvement to our
Backtracking solver. The current implementation uses MRV and cage bounds but does not
propagate all arc constraints to a fixed point. Adding AC-3 could reduce the 2.28
million constraint checks observed on the 9×9 puzzle. It would also make the solver a
stronger baseline for comparing GA and Memetic.

**Evidence strength: Low–Medium.** Directly relevant, but the public evidence is a
symposium abstract rather than a full peer-reviewed study.

## Synthesis: what the literature means for this project

**1. Exact methods are reliable but not automatically fast.** Backtracking, integer
programming, and SMT all guarantee a correct answer if they terminate, but their cost
depends heavily on propagation, modelling, and the solver engine. Melkonian's ILP is
fast because Gurobi does the heavy lifting; our Backtracking is fast on the saved 9×9
puzzle because MRV and cage pruning cut the tree, but it still performs many constraint
checks.

**2. Heuristics need a budget and a verification layer.** The GA and neural-network
papers report successful runs, but neither offers a guarantee. A high fitness value is
not a solution. This project therefore verifies every returned grid independently and
labels failed heuristic runs as best attempts.

**3. Hybridisation is a recurring theme.** Johanna et al. combine logic rules with a
GA; our Memetic Algorithm combines a GA with hill climbing. The literature suggests
that no single operator is enough on hard instances, and that domain knowledge
(cages, arithmetic, row/column structure) is valuable.

**4. Benchmarks in the literature are fragmented.** Papers use different sizes,
difficulty labels, trial counts, time limits, and hardware. Our saved experiment uses
three GA/MA trials per puzzle and one deterministic Backtracking run, which is enough
to show a reliability pattern but not enough for a definitive benchmark. The report
states this limitation explicitly.

**5. Reproducibility is rare.** Several papers do not provide code or data. This
project contributes an open-source implementation, a test suite, saved CSV/JSON
results, and a reproducible experiment runner. That is a meaningful contribution even
though the algorithms themselves are well known.

## References

Balcazar, J., & Hancock, S. (2019, May 7). *Solving the KenKen puzzle with arc
consistency-3*. Davidson College Verna Miller Case Symposium.
https://vmcsymposium.davidson.edu/2019/solving-the-kenken-puzzle-with-arc-consistency-3/

Boreland, B., Clement, G., & Kunze, H. (2015). Set selection dynamical system neural
networks with partial memories, with applications to Sudoku and KenKen puzzles.
*Neural Networks, 68*, 46–51. https://doi.org/10.1016/j.neunet.2015.04.008

Gerlach, J. R. (2010). Solving KenKen puzzles — by not playing. *Pharmaceutical
Programming, 3*(2), 92–98. https://doi.org/10.1179/175709310X12847352884285

Haraguchi, K., & Ono, H. (2015). How simple algorithms can solve Latin square
completion-type puzzles approximately. *Journal of Information Processing, 23*(3),
276–283. https://doi.org/10.2197/ipsjjip.23.276

Johanna, O., Lukas, S., & Saputra, K. V. I. (2012). Solving and modeling Ken-ken puzzle
by using hybrid genetics algorithm. In *Proceedings of the 1st International Conference
on Engineering and Technology Development (ICETD 2012)*. Universitas Bandar Lampung,
Indonesia.

Melkonian, V. (2016). An integer programming model for the KenKen problem. *American
Journal of Operations Research, 6*(3), 213–225.
https://doi.org/10.4236/ajor.2016.63022

## Further reading (not reviewed in detail)

England, C. (2020). *Solving KenKen using an SMT (integer) solver* [Preprint].
https://doi.org/10.13140/RG.2.2.30170.36808

Fitzsimmons, M., & Kunze, H. (2019). Combining Hopfield neural networks, with
applications to grid-based mathematics puzzles. *Neural Networks, 118*.
https://doi.org/10.1016/j.neunet.2019.06.005

Kanigara, M. T. (2025). *Puzzle KenKen solver menggunakan backtracking dengan constraint
propagation*. IF2211 Strategi Algoritma, Institut Teknologi Bandung.
