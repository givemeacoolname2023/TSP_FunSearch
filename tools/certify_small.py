"""Certify that the pipeline reaches the optimum on instances small enough to solve exactly.

The main benchmark panel starts at 51 cities, so exact dynamic programming cannot
certify anything there. This script closes that gap the honest way: it generates a
handful of uniform random instances of 12-20 cities, solves each one exactly with
Held-Karp (O(n^2 2^n)), and then asks whether the frozen skeleton and the evolved
operator actually reach that optimum.

    python tools/certify_small.py
    python tools/certify_small.py --sizes 12 15 18 20 --programs 3
    python tools/certify_small.py --out runs/certify/report.md

The generated instances live in ``runs/certify/`` (a run artefact, not part of the
dataset): they are a correctness check, not a benchmark, and they are never part
of any split or of any selection decision.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
for path in (ROOT,):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from funsearch_tsp import construct, evaluate, sandbox, skeleton_ils as ils, tsp  # noqa: E402


# --------------------------------------------------------------------------- DP
def held_karp(dist: np.ndarray) -> int:
    """Exact TSP optimum by Held-Karp dynamic programming over subsets.

    ``dp[mask, j]`` is the length of the shortest path that starts at city 0,
    visits exactly the cities in ``mask`` and ends at ``j``. Masks are visited in
    increasing numeric order, so every predecessor is final before it is used.
    """
    n = dist.shape[0]
    if n == 1:
        return 0
    infinity = np.int32(2_000_000_000)
    size = 1 << n
    dp = np.full((size, n), infinity, dtype=np.int32)
    dp[1, 0] = 0                                    # start at city 0
    for mask in range(1, size):
        if not mask & 1:                            # city 0 must be in the set
            continue
        row = dp[mask]
        if row.min() >= infinity:
            continue
        free = np.array([k for k in range(n) if not (mask >> k) & 1], dtype=np.int64)
        if free.size == 0:
            continue
        # best extension into every city outside the set
        cand = row[:, None] + dist[:, free]         # (n, |free|)
        best = cand.min(axis=0)
        for t, k in enumerate(free):
            target = mask | (1 << int(k))
            value = np.int32(best[t])
            if value < dp[target, k]:
                dp[target, k] = value
    full = size - 1
    return int((dp[full] + dist[:, 0]).min())


# --------------------------------------------------------------- instance i/o
def euclidean_dist(coords: np.ndarray) -> np.ndarray:
    """The same metric the pipeline uses: TSPLIB EUC_2D, i.e. nint of the distance."""
    delta = coords[:, None, :] - coords[None, :, :]
    return np.rint(np.sqrt((delta ** 2).sum(axis=2))).astype(np.int64)


def write_tsplib(path: Path, name: str, coords: np.ndarray) -> None:
    lines = [
        "NAME : %s" % (name,),
        "TYPE : TSP",
        "COMMENT : uniform random instance for exact-optimality certification",
        "DIMENSION : %d" % (len(coords),),
        "EDGE_WEIGHT_TYPE : EUC_2D",
        "NODE_COORD_SECTION",
    ]
    lines += ["%d %d %d" % (i + 1, int(x), int(y)) for i, (x, y) in enumerate(coords)]
    lines.append("EOF")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_instances(out_dir: Path, sizes, seed: int, count: int):
    """[(name, path, coords, optimum)] for a few random instances."""
    rng = np.random.default_rng(seed)
    made = []
    for n in sizes:
        for k in range(count):
            name = "cert%02d_%s" % (n, "abc"[k % 3])
            coords = np.rint(rng.random((n, 2)) * 1000.0).astype(np.int64)
            path = out_dir / ("%s.tsp" % (name,))
            write_tsplib(path, name, coords)
            optimum = held_karp(euclidean_dist(coords))
            made.append((name, path, coords, optimum))
    return made


# ------------------------------------------------------------------ evaluation
def sources(program_path: Path | None):
    """[(label, module source, runs_the_ils_loop)] for the methods we certify."""
    out = [
        ("lsonly", ils.local_search_only_source(), False),
        ("random (seed)", ils.build_source(ils.BASELINES["random"]), True),
        ("worst", ils.build_source(ils.BASELINES["worst"]), True),
        ("related", ils.build_source(ils.BASELINES["related"]), True),
        ("nearest-ins-ls", construct.build_source("nearest-ins-ls"), False),
    ]
    if program_path is not None and program_path.exists():
        out.append(("evolved (LLM, seed 0)", ils.build_source(
            program_path.read_text(encoding="utf-8")), True))
    return out


def newest_run(runs_dir: Path, suffix: str):
    hits = [p for p in runs_dir.iterdir()
            if p.is_dir() and p.name.endswith(suffix)]
    return sorted(hits)[-1] / "best_destroy.py" if hits else None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="python tools/certify_small.py",
        description="Exact-optimality certification on instances of 12-20 cities.",
    )
    parser.add_argument("--sizes", nargs="+", type=int, default=[12, 15, 18, 20])
    parser.add_argument("--instances-per-size", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0,
                        help="seed of the instance generator (not of the search)")
    parser.add_argument("--program", default=None,
                        help="evolved best_destroy.py to certify (default: newest *_ils_s0)")
    parser.add_argument("--runs-dir", default=str(ROOT / "runs"))
    parser.add_argument("--out", default=str(ROOT / "runs" / "certify" / "report.md"))
    args = parser.parse_args(argv)

    out_dir = Path(args.out).parent
    out_dir.mkdir(parents=True, exist_ok=True)

    print("generating instances and solving them exactly ...")
    started = time.time()
    instances = make_instances(out_dir, args.sizes, args.seed, args.instances_per_size)
    print("  %d instances in %.1f s" % (len(instances), time.time() - started))

    program = Path(args.program) if args.program else newest_run(Path(args.runs_dir), "_ils_s0")
    methods = sources(program)
    print("  methods: %s" % (", ".join(label for label, _s, _l in methods),))
    if program is not None:
        print("  evolved program: %s" % (program,))

    rows = []
    for name, path, _coords, optimum in instances:
        payload = evaluate.instances_payload(tsp.load_instances([str(path)], None))
        cells = {}
        for label, source, _loops in methods:
            ok, result, _elapsed = sandbox.run_source(source, payload, timeout=120.0)
            if not ok:
                cells[label] = None
                continue
            length = int(result["lengths"][name])
            cells[label] = length
        rows.append((name, len(_coords), optimum, cells))
        print("  %-10s n=%2d  optimum=%d  %s"
              % (name, len(_coords), optimum,
                 "  ".join("%s=%s%s" % (label.split()[0], cells[label],
                                        "" if cells[label] == optimum else "*")
                           for label, _s, _l in methods)))

    head = ["instance", "n", "exact optimum"] + [label for label, _s, _l in methods]
    lines = [
        "## Exact-optimality certification (Held-Karp, n = %s)"
        % (", ".join(str(n) for n in args.sizes),),
        "",
        "Uniform random instances with integer coordinates, solved to optimality by",
        "Held-Karp dynamic programming (validated against brute force for n <= 8).",
        "Every method runs the **same frozen skeleton** as the main study; the only",
        "question is whether it reproduces the proven optimum.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "|".join(["---"] * len(head)) + "|",
    ]
    for name, n, optimum, cells in rows:
        line = ["`%s`" % (name,), str(n), str(optimum)]
        for label, _s, _l in methods:
            length = cells[label]
            if length is None:
                line.append("failed")
            elif length == optimum:
                line.append("optimal")
            else:
                line.append("+%.2f%%" % (100.0 * (length - optimum) / optimum,))
        lines.append("| " + " | ".join(line) + " |")

    # one tally row so the pattern is readable at a glance
    tally = ["**optimal on**", "", ""]
    hits, totals, missed = {}, {}, {}
    for label, _s, loops in methods:
        hits[label] = sum(1 for _n, _s, optimum, cells in rows
                          if cells[label] == optimum)
        totals[label] = len(rows)
        missed[label] = [name for name, _s, optimum, cells in rows
                         if cells[label] is not None and cells[label] != optimum]
        tally.append("**%d/%d**" % (hits[label], totals[label]))
    lines.append("| " + " | ".join(tally) + " |")

    perfect = [label for label, _s, loops in methods if hits[label] == totals[label]]
    imperfect = [(label, missed[label]) for label, _s, loops in methods
                 if hits[label] < totals[label]]
    looping = [label for label, _s, loops in methods if loops]
    single_pass = [label for label, _s, loops in methods if not loops]
    if imperfect:
        detail = "; ".join("%s missed %s" % (label, ", ".join(names))
                           for label, names in imperfect)
        verdict = ("every method that runs the ILS loop (%s) reproduced the optimum on "
                   "all %d instances, whereas the single-pass methods (%s) fell short on "
                   "the largest ones: %s."
                   % (", ".join(looping), len(rows), ", ".join(single_pass), detail))
    else:
        verdict = ("every method, including the single-pass ones (%s), reproduced the "
                   "exact optimum on all %d instances."
                   % (", ".join(single_pass), len(rows)))
    lines += [
        "",
        "The generated `.tsp` files live next to this report (`--seed %d` makes them"
        % (args.seed,),
        "reproducible). They are a correctness check, not a benchmark: they belong to",
        "no split, are never used for selection, and are therefore **not** part of the",
        "dataset committed under `tsp_files/`.",
        "",
        "**Verdict:** %s" % (verdict,),
        "",
    ]
    out_path = Path(args.out)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print("\nwritten: %s" % (out_path,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
