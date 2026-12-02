"""Evaluate several methods on the large 'transfer' split.

``solve.py`` recomputes the random-destruction baseline on every call, because it
also reports each program's *score* (improvement over that baseline). The transfer
split only needs the **gap to the published optimum**, so this driver runs each
program once per instance and skips the baseline entirely -- about half the work
on instances where one ILS run takes minutes.

    python tools/eval_transfer.py                       # 5 methods, full split
    python tools/eval_transfer.py --max-instances 2     # smoke test
    python tools/eval_transfer.py --methods lsonly related llm

Writes ``runs/transfer/<label>.csv`` in the same column layout that
``tools/summarize.py`` reads, so the tables are produced the usual way.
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

from funsearch_tsp import construct, evaluate, sandbox, skeleton_ils as ils, solve, tsp  # noqa: E402

#: label -> zero-argument builder. ``solve.evaluate``-style baselines reuse the
#: same frozen skeleton, so the comparison stays matched.
METHODS = {
    "lsonly": lambda: ils.local_search_only_source(),
    "random": lambda: ils.build_source(ils.BASELINES["random"]),
    "worst": lambda: ils.build_source(ils.BASELINES["worst"]),
    "related": lambda: ils.build_source(ils.BASELINES["related"]),
    "nearest-ins-ls": lambda: construct.build_source("nearest-ins-ls"),
}


def newest_run(runs_dir: Path, suffix: str):
    hits = [p for p in runs_dir.iterdir() if p.is_dir() and p.name.endswith(suffix)]
    return sorted(hits)[-1] / "best_destroy.py" if hits else None


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python tools/eval_transfer.py",
        description="Gap-only evaluation of several methods on the transfer split.",
    )
    parser.add_argument("--group", default="transfer",
                        choices=["transfer", "final", "validation", "search"])
    parser.add_argument("--methods", nargs="+", default=None,
                        help="subset of %s, plus 'llm' / 'control' for the newest runs"
                             % (", ".join(sorted(METHODS)),))
    parser.add_argument("--max-instances", type=int, default=0,
                        help="evaluate only the first N instances (smoke test)")
    parser.add_argument("--timeout", type=float, default=1800.0, help="per instance (s)")
    parser.add_argument("--split", default=None)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--runs-dir", default=str(ROOT / "runs"))
    parser.add_argument("--out-dir", default=None,
                        help="default: runs/<group>_eval/")
    return parser.parse_args(argv)


def build_methods(args):
    """{label: source} for everything that was asked for."""
    runs_dir = Path(args.runs_dir)
    available = dict(METHODS)
    llm = newest_run(runs_dir, "_ils_s0")
    control = newest_run(runs_dir, "_ctl0")
    if llm is not None:
        available["llm"] = (lambda p=llm: ils.build_source(p.read_text(encoding="utf-8")))
    if control is not None:
        available["control"] = (
            lambda p=control: ils.build_source(p.read_text(encoding="utf-8")))
    wanted = args.methods or ["lsonly", "random", "worst", "related", "llm"]
    missing = [m for m in wanted if m not in available]
    if missing:
        raise SystemExit("unknown method(s): %s (choose from %s)"
                         % (", ".join(missing), ", ".join(sorted(available))))
    return {m: available[m]() for m in wanted}


def main(argv=None) -> int:
    args = parse_args(argv)
    names = solve.instances_for_group(args.group, args.split)
    if args.max_instances:
        names = names[:args.max_instances]
    optima = solve.load_known_optima()
    out_dir = Path(args.out_dir) if args.out_dir else Path(args.runs_dir) / (
        "%s_eval" % (args.group,))
    out_dir.mkdir(parents=True, exist_ok=True)

    methods = build_methods(args)
    print("group %s: %d instances; methods: %s"
          % (args.group, len(names), ", ".join(methods)))
    print("writing to %s" % (out_dir,))

    # load every instance once; the payload is reused by all methods
    payloads = {}
    for name in names:
        payloads[name] = evaluate.instances_payload(tsp.load_instances([name], args.data_dir))

    for label, source in methods.items():
        rows, started = [], time.time()
        for index, name in enumerate(names, 1):
            t0 = time.time()
            ok, result, _elapsed = sandbox.run_source(
                source, payloads[name], timeout=args.timeout)
            if not ok:
                print("  ! %-14s %-10s failed: %s" % (label, name, result))
                rows.append((name, None))
                continue
            length = int(result["lengths"][name])
            rows.append((name, length))
            best = optima.get(name)
            gap = 100.0 * (length - best) / best if best else None
            print("  %-14s %3d/%-3d %-10s n=%-5d len=%-8d gap=%s  (%.1f s)"
                  % (label, index, len(names), name, payloads[name][name]["n"], length,
                     "%.2f%%" % (gap,) if gap is not None else "-", time.time() - t0))

        out_path = out_dir / ("%s.csv" % (label,))
        with out_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["instance", "n", "nearest_neighbour", "funsearch",
                             "improvement_pct", "optimum", "gap_pct", "tour", "note"])
            for name, length in rows:
                best = optima.get(name)
                gap = ("%.4f" % (100.0 * (length - best) / best,)) if (length and best) else ""
                writer.writerow([name, payloads[name][name]["n"], "", length if length else "",
                                 "", best or "", gap, "", "" if length else "failed"])
        gaps = [float(r[1] and 100.0 * (r[1] - optima[r[0]]) / optima[r[0]])
                for r in [(n, l) for n, l in rows if l] if optima.get(r[0])]
        mean_gap = sum(gaps) / len(gaps) if gaps else float("nan")
        print("  %-14s done in %.0f s -> %s (mean gap %.2f%%)"
              % (label, time.time() - started, out_path, mean_gap))

    print("\nnow build the table with:\n  python tools\\summarize.py --group %s %s"
          % (args.group, " ".join("--method %s %s" % (m, out_dir / ("%s.csv" % m))
                                  for m in methods)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
