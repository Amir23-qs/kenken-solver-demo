"""Generate separate GA and Memetic convergence plots for the report.

This script is intentionally separate from ``src.experiments`` so that the
saved comparison CSV/JSON files are not overwritten. It runs the same
per-size presets and seeds used by the saved experiment, records the best
fitness after every generation, and writes:

    data/results/convergence.csv
    data/results/convergence_ga.png
    data/results/convergence_memetic.png

Run from the project root:

    python docs/make_convergence_plots.py
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.experiments import experiment_config  # noqa: E402
from src.kenken import load_puzzle_from_json  # noqa: E402
from src.metrics import run_with_metrics  # noqa: E402

PUZZLES = ["4x4_easy", "6x6_medium", "9x9_hard"]
LABELS = {"4x4_easy": "4x4", "6x6_medium": "6x6", "9x9_hard": "9x9"}
SOLVERS = {}
ALGO_KEYS = {"GA": "Genetic Algorithm", "Memetic": "Memetic Algorithm"}


def _solver_map():
    from src.genetic import solve_ga
    from src.memetic import solve_memetic
    return {"GA": solve_ga, "Memetic": solve_memetic}


def _clean_history(history):
    """Clamp the raw best-fitness trace to the same display range as metrics."""
    return [min(1.0, max(0.0001, float(v))) for v in history]


def collect():
    possible = set(PUZZLES)
    config = experiment_config(PUZZLES, trials=3, base_seed=0, time_limit=30.0)
    rows = []
    traces = {"GA": {}, "Memetic": {}}
    for pcfg in config["puzzles"]:
        if pcfg["name"] not in possible:
            continue
        puzzle = load_puzzle_from_json(pcfg["path"])
        name = pcfg["name"]
        for algo in ("GA", "Memetic"):
            acfg = pcfg["algorithms"][algo]
            params = dict(acfg["params"])
            solver = SOLVERS[algo]
            traces[algo][name] = []
            for seed in config["seeds"]:
                metrics = run_with_metrics(
                    ALGO_KEYS[algo], solver, puzzle, puzzle_name=name,
                    seed=seed, **params)
                history = _clean_history(metrics.history)
                traces[algo][name].append((seed, history, metrics))
                for generation, fitness in enumerate(history, start=1):
                    rows.append({
                        "algorithm": algo,
                        "puzzle": name,
                        "seed": seed,
                        "generation": generation,
                        "best_fitness": round(fitness, 6),
                        "solved": bool(metrics.solved),
                        "generations": metrics.generations,
                        "time_seconds": metrics.time_seconds,
                    })
                print("%-8s %-10s seed=%d solved=%s generations=%s time=%.3fs"
                      % (algo, name, seed, metrics.solved,
                         metrics.generations, metrics.time_seconds))
    return traces, rows


def load_saved_traces():
    """Rebuild the plotting data from convergence.csv without rerunning solvers."""
    traces = {"GA": {name: [] for name in PUZZLES},
              "Memetic": {name: [] for name in PUZZLES}}
    grouped = {}
    path = ROOT / "data" / "results" / "convergence.csv"
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["algorithm"], row["puzzle"], int(row["seed"]))
            grouped.setdefault(key, []).append(row)
    for (algo, puzzle, seed), rows in grouped.items():
        rows.sort(key=lambda r: int(r["generation"]))
        history = [float(r["best_fitness"]) for r in rows]
        metrics = SimpleNamespace(
            solved=rows[0]["solved"] == "True",
            generations=int(rows[0]["generations"]),
            time_seconds=float(rows[0]["time_seconds"]),
        )
        traces[algo][puzzle].append((seed, history, metrics))
    for algo in traces:
        for puzzle in traces[algo]:
            traces[algo][puzzle].sort(key=lambda item: item[0])
    return traces


def plot(traces, algorithm, out_path):
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), sharey=True)
    colors = ["#1F3864", "#2E7D7B", "#B42318"]
    for ax, name in zip(axes, PUZZLES):
        for (seed, history, metrics), color in zip(traces[algorithm][name], colors):
            xs = range(1, len(history) + 1)
            label = "seed %d — %s" % (
                seed, "solved" if metrics.solved else "best attempt")
            ax.plot(xs, history, color=color, linewidth=1.6, marker="o",
                    markersize=3, label=label)
        ax.axhline(1.0, color="#9aa4b2", linestyle="--", linewidth=1)
        longest = max(len(item[1]) for item in traces[algorithm][name])
        ax.set_xlim(0, max(2, longest) + 1)
        ax.set_title(LABELS[name])
        ax.set_xlabel("generation")
        ax.grid(alpha=0.2)
        ax.legend(fontsize=7.5, loc="lower right")
    axes[0].set_ylabel("best fitness")
    axes[0].set_ylim(0.0, 1.03)
    fig.suptitle("%s: best fitness across generations" % algorithm, y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot-only", action="store_true",
                        help="replot from data/results/convergence.csv")
    args = parser.parse_args()
    results = ROOT / "data" / "results"
    results.mkdir(parents=True, exist_ok=True)
    if args.plot_only:
        traces = load_saved_traces()
    else:
        global SOLVERS
        SOLVERS = _solver_map()
        traces, rows = collect()
        with open(results / "convergence.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    plot(traces, "GA", results / "convergence_ga.png")
    plot(traces, "Memetic", results / "convergence_memetic.png")
    print("saved convergence_ga.png and convergence_memetic.png")


if __name__ == "__main__":
    main()
