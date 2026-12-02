"""Evaluate an external solver on one split, as a *contextual reference*.

This is deliberately not a budget-matched competitor: OR-Tools is a mature
branch-and-cut / guided-local-search solver, while this project searches over
40-150 candidate programs inside a frozen heuristic. What the comparison answers
is "how much room does a mature solver still leave on the table", not "who wins".

    python tools/eval_external.py --group final --time-limit 10
    python tools/eval_external.py --group final --max-instances 2   # smoke test

Requires the optional dependency:  pip install ortools
Writes runs/external_eval/<solver>_<group>.csv in the column layout that
tools/summarize.py reads.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for path in (ROOT,):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from funsearch_tsp import solve, tsp  # noqa: E402


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python tools/eval_external.py",
        description="Run an external solver on one split (contextual reference only).",
    )
    parser.add_argument("--solver", default="ortools", choices=["ortools"])
    parser.add_argument("--group", default="final",
                        choices=["search", "validation", "final", "transfer"])
    parser.add_argument("--time-limit", type=float, default=10.0,
                        help="wall-clock budget per instance in seconds (default 10)")
    parser.add_argument("--seed", type=int, default=0,
                        help="solver random seed (does not affect the instances)")
    parser.add_argument("--max-instances", type=int, default=0)
    parser.add_argument("--split", default=None)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--out", default=None,
                        help="default runs/external_eval/<solver>_<group>.csv")
    return parser.parse_args(argv)


def solve_ortools(matrix, time_limit: float, seed: int):
    """Shortest tour found within ``time_limit`` seconds, or (None, None)."""
    try:
        from ortools.constraint_solver import pywrapcp, routing_enums_pb2
    except ImportError:
        raise SystemExit("this tool needs `pip install ortools` (optional dependency)")

    n = int(matrix.shape[0])
    manager = pywrapcp.RoutingIndexManager(n, 1, 0)
    routing = pywrapcp.RoutingModel(manager)

    # Register the matrix natively: a Python callback is called once per arc
    # relaxation and quickly becomes the bottleneck, which would understate what
    # the solver can do within the same wall clock.
    matrix_list = matrix.astype(int).tolist()
    transit = routing.RegisterTransitMatrix(matrix_list)
    routing.SetArcCostEvaluatorOfAllVehicles(transit)

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    params.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    params.time_limit.seconds = int(max(1, round(time_limit)))

    solution = routing.SolveWithParameters(params)
    if solution is None:
        return None, None
    order, index = [], routing.Start(0)
    while not routing.IsEnd(index):
        order.append(manager.IndexToNode(index))
        index = solution.Value(routing.NextVar(index))
    length = sum(int(matrix[order[i]][order[(i + 1) % len(order)]])
                 for i in range(len(order)))
    return order, length


def main(argv=None) -> int:
    args = parse_args(argv)
    names = solve.instances_for_group(args.group, args.split)
    if args.max_instances:
        names = names[:args.max_instances]
    optima = solve.load_known_optima()

    out_path = Path(args.out) if args.out else (
        Path(ROOT) / "runs" / "external_eval" / ("%s_%s.csv" % (args.solver, args.group)))
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("%s on the %s split: %d instances, %.0f s per instance"
          % (args.solver, args.group, len(names), args.time_limit))
    rows = []
    for i, name in enumerate(names, 1):
        instance = tsp.load_instance(name, args.data_dir)
        started = time.time()
        order, length = solve_ortools(instance.dist, args.time_limit, args.seed)
        elapsed = time.time() - started
        best = optima.get(name)
        if length is None:
            print("  %-10s n=%-5d FAILED after %.1f s" % (name, instance.n, elapsed))
            rows.append((name, instance.n, None))
            continue
        gap = 100.0 * (length - best) / best if best else None
        print("  %3d/%-3d %-10s n=%-5d len=%-8d gap=%-7s (%.1f s)"
              % (i, len(names), name, instance.n, length,
                 "%.2f%%" % (gap,) if gap is not None else "-", elapsed))
        rows.append((name, instance.n, length))

    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["instance", "n", "nearest_neighbour", "funsearch",
                         "improvement_pct", "optimum", "gap_pct", "tour", "note"])
        for name, n, length in rows:
            best = optima.get(name)
            gap = ("%.4f" % (100.0 * (length - best) / best,)) if (length and best) else ""
            writer.writerow([name, n, "", length if length else "", "", best or "", gap,
                             "", "" if length else "failed"])

    gaps = [100.0 * (length - optima[name]) / optima[name]
            for name, _n, length in rows if length and optima.get(name)]
    if gaps:
        print("\nmean gap over %d instances: %.2f%%   (worst %.2f%%)"
              % (len(gaps), sum(gaps) / len(gaps), max(gaps)))
    print("written: %s" % (out_path,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
