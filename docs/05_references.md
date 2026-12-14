<div class="title-block">
<div class="kicker">Course Project · Supporting Document</div>
<h1>References</h1>
<div class="subtitle">Consolidated bibliography in APA 7 style</div>
<div class="meta">KenKen Puzzle Solver · December 2026</div>
</div>

<div class="callout">
<strong>Style note.</strong> References follow APA 7 as closely as the available metadata
allows. Where a source does not expose page numbers or a peer-review status, the entry
does not invent them. DOIs and stable URLs are included where available. The same
sources are cited in the report and in the paper reviews.
</div>

## Research papers and books

Balcazar, J., & Hancock, S. (2019, May 7). *Solving the KenKen puzzle with arc
consistency-3*. Davidson College Verna Miller Case Symposium.
https://vmcsymposium.davidson.edu/2019/solving-the-kenken-puzzle-with-arc-consistency-3/

Boreland, B., Clement, G., & Kunze, H. (2015). Set selection dynamical system neural
networks with partial memories, with applications to Sudoku and KenKen puzzles.
*Neural Networks, 68*, 46–51. https://doi.org/10.1016/j.neunet.2015.04.008

England, C. (2020). *Solving KenKen using an SMT (integer) solver* [Preprint].
https://doi.org/10.13140/RG.2.2.30170.36808

Fitzsimmons, M., & Kunze, H. (2019). Combining Hopfield neural networks, with
applications to grid-based mathematics puzzles. *Neural Networks, 118*.
https://doi.org/10.1016/j.neunet.2019.06.005

Gerlach, J. R. (2010). Solving KenKen puzzles — by not playing. *Pharmaceutical
Programming, 3*(2), 92–98. https://doi.org/10.1179/175709310X12847352884285

Goldberg, D. E. (1989). *Genetic algorithms in search, optimization, and machine
learning*. Addison-Wesley.

Haraguchi, K., & Ono, H. (2015). How simple algorithms can solve Latin square
completion-type puzzles approximately. *Journal of Information Processing, 23*(3),
276–283. https://doi.org/10.2197/ipsjjip.23.276

Haralick, R. M., & Elliott, G. L. (1980). Increasing tree search efficiency for
constraint satisfaction problems. *Artificial Intelligence, 14*(3), 263–313.
https://doi.org/10.1016/0004-3702(80)90051-X

Johanna, O., Lukas, S., & Saputra, K. V. I. (2012). Solving and modeling Ken-ken puzzle
by using hybrid genetics algorithm. In *Proceedings of the 1st International Conference
on Engineering and Technology Development (ICETD 2012)*. Universitas Bandar Lampung,
Indonesia.

Kanigara, M. T. (2025). *Puzzle KenKen solver menggunakan backtracking dengan constraint
propagation*. IF2211 Strategi Algoritma, Institut Teknologi Bandung.
https://informatika.stei.itb.ac.id/~rinaldi.munir/Stmik/2024-2025/Makalah2025/Makalah-IF2211-Strategi-Algoritma-2025%20(156).pdf

Melkonian, V. (2016). An integer programming model for the KenKen problem. *American
Journal of Operations Research, 6*(3), 213–225.
https://doi.org/10.4236/ajor.2016.63022

Moscato, P. (1989). *On evolution, search, optimization, genetic algorithms and martial
arts: Towards memetic algorithms* (C3P Report 826). Caltech Concurrent Computation
Program.

Russell, S. J., & Norvig, P. (2020). *Artificial intelligence: A modern approach*
(4th ed.). Pearson.

Smith, H. (2019). *Parallel KenKen solver report* (COMS 4995 report). Columbia
University. https://www.cs.columbia.edu/~sedwards/classes/2019/4995-fall/reports/kenken.pdf

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical
inference. *Journal of the American Statistical Association, 22*(158), 209–212.
https://doi.org/10.1080/01621459.1927.10502953

## Software and documentation

Matplotlib development team. (2026). *Matplotlib documentation*.
https://matplotlib.org/stable/

pandas development team. (2026). *pandas documentation*.
https://pandas.pydata.org/docs/

pytest development team. (2026). *pytest documentation*.
https://docs.pytest.org/en/stable/

Python Software Foundation. (2026). *Python 3 documentation*.
https://docs.python.org/3/

Python Software Foundation. (2026). *tkinter — Python interface to Tcl/Tk*.
https://docs.python.org/3/library/tkinter.html

## Project sources

The project's own code, tests, puzzles, and saved results are cited by path rather than
as external publications:

- `src/kenken.py` — puzzle and cage model, validation, JSON input/output.
- `src/backtracking.py` — MRV backtracking solver.
- `src/genetic.py` — genetic algorithm.
- `src/memetic.py` — memetic algorithm.
- `src/metrics.py` — independent verification and metrics.
- `src/experiments.py` — reproducible experiment runner.
- `src/settings.py` — per-size parameter presets.
- `src/progress.py` — live progress events.
- `src/ui.py` — Tkinter desktop application.
- `tests/` — automated test suite.
- `data/puzzles/` — predefined and custom puzzles.
- `data/results/` — `comparison.csv`, `trials.csv`, `results.json`, and charts.

## Citation notes

- The report's reference list is intentionally shorter than this consolidated list.
  This document includes additional sources consulted during the paper review and
  background reading.
- Balcazar and Hancock (2019) is a symposium presentation. It is included for its direct
  relevance to DFS + AC-3, not as peer-reviewed evidence.
- England (2020) and Kanigara (2025) are preprints or student papers. They are listed as
  further reading and are not used to support the project's experimental claims.
- The project does not claim that any reviewed paper used the same puzzles, budgets, or
  hardware as this project. Comparisons are qualitative unless explicitly stated.
