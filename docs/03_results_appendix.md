<div class="title-block">
<div class="kicker">Supporting Document</div>
<h1>Results Appendix</h1>
<div class="subtitle">KenKen experiment summary, charts, and per-trial evidence</div>
</div>

## 1. Experiment configuration

| Item | Value |
|---|---|
| Puzzles | `4x4_easy`, `6x6_medium`, `9x9_hard` |
| Algorithms | Backtracking, GA, Memetic |
| GA/MA trials | 3 per puzzle |
| Backtracking runs | 1 per puzzle |
| Seeds | 0, 1, 2 |
| Time limit | 30 seconds |
| Evaluation budgets | 20,000 / 100,000 / 200,000 |
| Environment | Windows 11, Python 3.14.3, pandas 3.1.1 |

The GA and Memetic Algorithm receive the same evaluation budget, generation limit, and
time limit. Backtracking is deterministic and is measured with search statistics rather
than fitness evaluations.

## 2. Summary table

<!-- RESULTS_TABLE_1 -->

<div class="caption">Table 1. Success, time, and fitness. Success is based on independent verification, not on the solver's own claim.</div>

<!-- RESULTS_TABLE_2 -->

<div class="caption">Table 2. Effort metrics. “—” means the metric does not apply to that algorithm.</div>

## 3. Charts

![Average solving time](../data/results/time_comparison.png){: .chart }

<div class="caption">Figure 1. Average solving time. The GA reaches the 30-second limit on 9×9; Backtracking finishes in 10.734 seconds.</div>

![Success rate](../data/results/success_rate.png){: .chart }

<div class="caption">Figure 2. Success rate. The exact solver is reliable; the heuristics degrade as the grid grows.</div>

![GA convergence](../data/results/convergence_ga.png)

<div class="caption">Figure 3. GA best fitness after every generation, three seeds per puzzle. A flat trace is a plateau; a trace reaching 1.0 is a verified solution.</div>

![Memetic convergence](../data/results/convergence_memetic.png)

<div class="caption">Figure 4. Memetic best fitness after every generation, three seeds per puzzle. The 4×4 and 6×6 traces are short because local search solves them in the first few generations.</div>

The raw generation-by-generation data is in `data/results/convergence.csv`. It was
generated with `python docs/make_convergence_plots.py`, which uses the same presets and
seeds as the saved three-puzzle experiment. The two algorithms are plotted separately
because their generation counts differ by more than an order of magnitude.

## 4. Operator and parameter ablation

A one-factor-at-a-time ablation on the 6×6 puzzle isolates the contribution of the main
operators. Each variant changes one setting from the tuned preset and uses seeds 0–2 with
the same 100,000-evaluation and 30-second limits.

<!-- ABLATION_TABLE -->

<div class="caption">Table 3. 6×6 ablation from <code>data/results/ablation_6x6.csv</code>. Solved counts are out of three runs.</div>

The largest effect is local search: the default Memetic Algorithm solves 3/3, while the
same configuration with local search disabled solves 1/3. Removing elitism or guided
mutation from the GA also loses the single solved run in this sample, while random parent
selection performs worst overall. The sample is small, so these are directional signals,
not statistically significant differences.

## 5. Per-trial evidence

<!-- TRIALS_TABLE -->

<div class="caption">Table 4. Every individual run from <code>data/results/trials.csv</code>.</div>

## 6. Interpretation notes

- **Backtracking** solved all three puzzles. On 9×9 it explored 81 nodes but performed
  5,778 backtracks and 2,277,351 constraint checks, so “few nodes” does not mean “cheap
  work.”
- **Memetic** solved 3/3 trials on 4×4 and 6×6, but 0/3 on 9×9. Its 9×9 average best
  fitness was 0.8676.
- **GA** solved 2/3 trials on 4×4, 1/3 on 6×6, and 0/3 on 9×9. Its 9×9 runs reached the
  30-second limit.
- The sample is small: three GA/MA trials produce wide confidence intervals. Treat the
  results as a clear reliability pattern, not a definitive benchmark.
- `reported_but_invalid` is zero in the saved summary: no solver claimed a solution
  that failed independent verification.

## 7. Reproducing the results

```powershell
python -m src.experiments
python docs\make_convergence_plots.py
python docs\make_ablation_6x6.py
```

The first command writes `comparison.csv`, `trials.csv`, `results.json`,
`time_comparison.png`, and `success_rate.png` into `data/results/`. The second writes
`convergence.csv`, `convergence_ga.png`, and `convergence_memetic.png`; it takes several
minutes because it reruns the 18 GA/MA traces. The third writes `ablation_6x6.csv` and
takes longer still. Replot from existing traces with:

```powershell
python docs\make_convergence_plots.py --plot-only
```
