"""Small 6x6 ablation for the report's analysis section.

This is supplementary evidence, not a replacement for the saved three-puzzle
experiment. Each variant changes one factor at a time from the tuned 6x6
preset and runs the same three seeds (0, 1, 2).

Output: data/results/ablation_6x6.csv

Run from the project root:

    python docs/make_ablation_6x6.py
"""
from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import src.genetic as genetic  # noqa: E402
from src.experiments import _load_puzzle  # noqa: E402
from src.genetic import solve_ga  # noqa: E402
from src.memetic import solve_memetic  # noqa: E402
from src.metrics import run_with_metrics  # noqa: E402
from src.settings import settings_for  # noqa: E402

PUZZLE = "6x6_medium"
SEEDS = (0, 1, 2)
BUDGET = 100000
TIME_LIMIT = 30.0


def _one_point_crossover(parent1, parent2, rng=None):
    """Row-level one-point crossover (alternative to row-wise uniform)."""
    rng = rng if rng is not None else random
    cut = rng.randrange(1, len(parent1))
    return [row[:] for row in parent1[:cut]] + [row[:] for row in parent2[cut:]]


def _random_selection(pop, fits, k=3, rng=None):
    """Uniform random parent selection (no tournament pressure)."""
    rng = rng if rng is not None else random
    return pop[rng.randrange(len(pop))]


def _ga_variants():
    s = settings_for(6)["ga"]
    base = dict(pop_size=s["pop_size"], generations=s["generations"],
                mutation_rate=s["mutation_rate"], elitism=s["elitism"],
                tournament_size=s["tournament_size"], patience=s["patience"],
                max_evaluations=BUDGET, time_limit=TIME_LIMIT,
                guided_mutation=True)
    return [
        ("GA default", base, None),
        ("GA pop=100", dict(base, pop_size=100), None),
        ("GA pop=500", dict(base, pop_size=500), None),
        ("GA mutation=0.15", dict(base, mutation_rate=0.15), None),
        ("GA mutation=0.30", dict(base, mutation_rate=0.30), None),
        ("GA tournament=2", dict(base, tournament_size=2), None),
        ("GA elitism=0", dict(base, elitism=0), None),
        ("GA no guided mutation", dict(base, guided_mutation=False), None),
        ("GA one-point crossover", base, "one_point"),
        ("GA random parents", base, "random_selection"),
    ]


def _ma_variants():
    s = settings_for(6)["ma"]
    base = dict(pop_size=s["pop_size"], generations=s["generations"],
                mutation_rate=s["mutation_rate"], elitism=s["elitism"],
                tournament_size=s["tournament_size"], patience=s["patience"],
                local_search_steps=s["local_search_steps"],
                local_search_rate=s["local_search_rate"],
                local_search_freq=s["local_search_freq"],
                max_evaluations=BUDGET, time_limit=TIME_LIMIT)
    return [
        ("MA default", base, None),
        ("MA local search off", dict(base, local_search_rate=0.0), None),
        ("MA local steps=5", dict(base, local_search_steps=5), None),
        ("MA pop=100", dict(base, pop_size=100), None),
        ("MA elitism=0", dict(base, elitism=0), None),
    ]


def run_variant(name, params, patch, solver, puzzle):
    rows = []
    saved_crossover = genetic.crossover
    saved_selection = genetic.tournament_selection
    try:
        if patch == "one_point":
            genetic.crossover = _one_point_crossover
        elif patch == "random_selection":
            genetic.tournament_selection = _random_selection
        for seed in SEEDS:
            m = run_with_metrics(name, solver, puzzle, puzzle_name=PUZZLE,
                                 seed=seed, **params)
            rows.append({
                "algorithm": "GA" if name.startswith("GA") else "Memetic",
                "variant": name,
                "seed": seed,
                "solved": m.solved,
                "time_seconds": m.time_seconds,
                "fitness": m.fitness,
                "evaluations": m.evaluations,
                "generations": m.generations,
                "restarts": m.restarts,
            })
            print("%-24s seed=%d solved=%-5s time=%6.3fs fitness=%.4f"
                  % (name, seed, m.solved, m.time_seconds, m.fitness))
    finally:
        genetic.crossover = saved_crossover
        genetic.tournament_selection = saved_selection
    return rows


def summarize(rows):
    out = []
    for name in dict.fromkeys(r["variant"] for r in rows):
        group = [r for r in rows if r["variant"] == name]
        out.append({
            "variant": name,
            "solved_runs": sum(1 for r in group if r["solved"]),
            "trials": len(group),
            "avg_time": round(sum(r["time_seconds"] for r in group) / len(group), 4),
            "avg_fitness": round(sum(r["fitness"] for r in group) / len(group), 4),
            "avg_evaluations": round(
                sum(r["evaluations"] or 0 for r in group) / len(group), 1),
            "avg_generations": round(
                sum(r["generations"] or 0 for r in group) / len(group), 1),
        })
    return out


def main():
    puzzle, _ = _load_puzzle(PUZZLE)
    rows = []
    for name, params, patch in _ga_variants():
        rows.extend(run_variant(name, params, patch, solve_ga, puzzle))
    for name, params, patch in _ma_variants():
        rows.extend(run_variant(name, params, patch, solve_memetic, puzzle))

    out_dir = ROOT / "data" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "ablation_6x6.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print("\nSummary")
    print("%-24s %-6s %-8s %-9s %-9s" % (
        "variant", "solved", "avg_time", "avg_fit", "avg_evals"))
    for row in summarize(rows):
        print("%-24s %d/%d   %8.3f  %8.4f  %9.0f" % (
            row["variant"], row["solved_runs"], row["trials"],
            row["avg_time"], row["avg_fitness"], row["avg_evaluations"]))
    print("\nsaved data/results/ablation_6x6.csv")


if __name__ == "__main__":
    main()
