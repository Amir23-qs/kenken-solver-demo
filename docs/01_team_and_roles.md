<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>Team and Roles</h1>
<div class="subtitle">KenKen Puzzle Solver — responsibilities and contribution record</div>
</div>

<div class="callout">
<strong>How to complete this page.</strong> Replace each bracketed field with the final
team member name, university ID, and agreed role. The contribution percentages are
placeholders; adjust them to match the team's actual work.
</div>

## Team members

| Member | ID | Primary role | Main contributions | Share |
|---|---|---|---|---|
| Amir Ashraf | 212400979 | Team lead / integration | Coordination, repository setup, integration, final review | TBD |
| [Member 2] | [ID] | Backtracking | MRV search, cage pruning, solver statistics, backtracking tests | TBD |
| [Member 3] | [ID] | Evolutionary algorithms | GA and Memetic implementation, fitness, mutation, local search | TBD |
| [Member 4] | [ID] | GUI / UX | Tkinter application, puzzle editor, live progress, result display | TBD |
| [Member 5] | [ID] | Experiments / metrics | Verification layer, experiment runner, CSV/JSON outputs, charts | TBD |
| [Member 6] | [ID] | Testing / documentation | Test suite, README, project guide, report and presentation support | TBD |

## Contribution matrix

| Work area | Lead | Support | Evidence |
|---|---|---|---|
| Puzzle model and validation | [Member 2] | [Member 3] | `src/kenken.py`, model tests |
| Backtracking solver | [Member 2] | Amir Ashraf | `src/backtracking.py`, solver tests |
| Genetic Algorithm | [Member 3] | [Member 5] | `src/genetic.py`, GA tests |
| Memetic Algorithm | [Member 3] | [Member 2] | `src/memetic.py`, local-search tests |
| GUI and live solving | [Member 4] | Amir Ashraf | `src/ui.py`, GUI tests |
| Metrics and verification | [Member 5] | [Member 6] | `src/metrics.py`, independent checks |
| Experiments and results | [Member 5] | [Member 3] | `src/experiments.py`, `data/results/` |
| Tests and documentation | [Member 6] | All | `tests/`, `README.md`, `PROJECT_GUIDE.md` |
| Report and presentation | Amir Ashraf | All | Submission package |

## Team practices

- **Weekly review:** compare results, review open issues, and agree the next milestone.
- **Code ownership:** each area has a lead, but changes are reviewed by at least one other member.
- **Verification first:** no result is reported as a solution until the independent checker accepts it.
- **Reproducibility:** experiments use recorded seeds, budgets, and time limits.
- **Honest reporting:** failed heuristic runs are reported as best attempts, not as solutions.

<div class="callout">
<strong>Declaration.</strong> We confirm that the contribution record above reflects the
work performed by the team. [Add signatures or student declarations if required by the course.]
</div>
