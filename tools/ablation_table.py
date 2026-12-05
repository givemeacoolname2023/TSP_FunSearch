"""Leave-one-out feature ablation table.

For every feature (except ``noise``, which the seed program needs), the search is
re-run with that one feature removed from the evolvable space.  This script
collects those runs and calls ``tools/summarize.py`` once, producing a table plus
a paired test of "all features" against "all but one".

    python tools/ablation_table.py                  # final split
    python tools/ablation_table.py --group search
    python tools/ablation_table.py --all-splits

Runs must exist as ``runs/<ts>_lo_<feature>_s<k>/<split>.csv`` (produced by
``python -m funsearch_tsp.run --sampler random-linear --features ...``) plus the
baseline ``runs/<ts>_ctl<k>/<split>.csv`` with all seven features.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
for path in (ROOT, TOOLS):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import summarize  # noqa: E402

#: ``noise`` is deliberately absent: the trivial seed program reads it, so it
#: cannot be removed without changing what "score 0" means.
FEATURES = ("gap", "saving", "related", "density", "angle", "pos")

LO_PATTERN = re.compile(r"lo_([a-z]+)_s(\d+)")
BASE_PATTERN = re.compile(r"ctl(\d+)")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python tools/ablation_table.py",
        description="Leave-one-out feature ablation, summarised from existing runs.",
    )
    parser.add_argument("--runs-dir", default=str(ROOT / "runs"))
    parser.add_argument("--group", default="final", choices=["search", "validation", "final"])
    parser.add_argument("--all-splits", action="store_true",
                        help="write one table per split")
    parser.add_argument("--metric", choices=["gap", "length"], default="gap")
    parser.add_argument("--out", default=None,
                        help="output markdown (default runs/summary_ablation_<group>.md)")
    return parser.parse_args(argv)


def collect(runs_dir: Path, group: str):
    """{label: [csv paths sorted by seed]} for the baseline and each ablation."""
    base, ablated = [], {}
    for directory in sorted(p for p in runs_dir.iterdir() if p.is_dir()):
        csv_path = directory / ("%s.csv" % (group,))
        if not csv_path.is_file():
            continue
        # Match the tag (the part after the timestamp), not the whole directory
        # name: a "<ts>_big_ctl0" probe would otherwise be pooled into the
        # baseline column as a fourth seed, shifting "all 7 features" by 0.02.
        parts = directory.name.split("_", 1)
        tag = parts[1] if len(parts) == 2 else ""
        lo = LO_PATTERN.fullmatch(tag)
        if lo:
            ablated.setdefault(lo.group(1), []).append((int(lo.group(2)), csv_path))
            continue
        if tag.startswith("raw_"):         # raw-distance controls are a different config
            continue
        ctl = BASE_PATTERN.fullmatch(tag)
        if ctl:
            base.append((int(ctl.group(1)), csv_path))

    out = {}
    if base:
        out["all 7 features"] = [p for _, p in sorted(base)]
    for feature in FEATURES:
        if feature in ablated:
            out["without %s" % (feature,)] = [p for _, p in sorted(ablated[feature])]
    return out


def main(argv=None) -> int:
    args = parse_args(argv)
    runs_dir = Path(args.runs_dir)
    groups = ["search", "validation", "final"] if args.all_splits else [args.group]

    written = []
    for group in groups:
        methods = collect(runs_dir, group)
        if "all 7 features" not in methods:
            raise SystemExit("no control runs found for the %s split" % (group,))
        if len(methods) < 2:
            raise SystemExit("no leave-one-out runs found for the %s split" % (group,))

        out_path = Path(args.out) if args.out else runs_dir / (
            "summary_ablation_%s.md" % (group,))
        argv_out = ["--group", group, "--metric", args.metric]
        for label, paths in methods.items():
            argv_out += ["--method", label] + [str(p) for p in paths]
        for label in methods:
            if label != "all 7 features":
                argv_out += ["--pair", "all 7 features", label]
        argv_out += ["--out", str(out_path)]

        print("=" * 70)
        print("ablation for the %s split -> %s" % (group, out_path))
        print("=" * 70)
        summarize.main(argv_out)
        written.append(out_path)

    print("")
    for path in written:
        print("written: %s" % (path,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
