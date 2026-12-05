"""Vector figures for the final report, drawn at the size they are printed at.

The figures in ``runs/figures`` are raster images sized for a screen; including them
at 0.85 of the text width shrinks their 8 pt fonts to 4-5 pt. These versions are
drawn on a canvas of exactly the printed width (15.2 cm = 0.95 of the 16 cm text
block) with 7 pt fonts, and saved as PDF, so they stay legible and sharp at any
zoom in the PDF viewer.

    python tools/make_report_figures.py

Writes docs/final_report/figs/*.pdf.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
for path in (ROOT, ROOT / "tools"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import ablation_table  # noqa: E402
import make_tables  # noqa: E402
import plot_figures as pf  # noqa: E402
import summarize  # noqa: E402

OUT = ROOT / "docs" / "final_report" / "figs"
W = 5.98                     # inches == 15.2 cm, the printed width of every figure
INK = "#333333"

# The course requires Times New Roman. Drawing the figures with the real TTF
# (not matplotlib's default DejaVu) keeps the captions and axis labels in the
# same face as the body text, and fonttype 42 embeds the glyphs into the PDF.
matplotlib.rcParams.update({
    "pdf.fonttype": 42,      # embed TrueType, not Type-3
    "ps.fonttype": 42,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Times New Roman",
    "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": "Times New Roman:bold",
    "font.size": 7,
    "axes.titlesize": 7.5,
    "axes.labelsize": 7,
    "xtick.labelsize": 6.5,
    "ytick.labelsize": 6.5,
    "legend.fontsize": 6.3,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "lines.linewidth": 1.0,
})


def _save(fig, name: str):
    out = OUT / name
    # crop to the content box: with the tiny tight_layout pads used here the
    # rightmost tick label of a panel can otherwise fall outside the page
    fig.savefig(out, format="pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("  %-22s -> %s" % (name, out.relative_to(ROOT)))
    return out


def _clean(axis):
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    axis.grid(alpha=0.25, lw=0.5)
    axis.set_axisbelow(True)


# ------------------------------------------------------------------ F1 convergence
def convergence(runs_dir: Path):
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.35), sharey=True)
    for axis, (_key, title, series) in zip(axes, pf.CONVERGENCE_SERIES):
        for label, tag, colour, style in series:
            run = pf.run_with_tag(runs_dir, tag)
            if run is None:
                continue
            rows = pf.load_programs(run / "programs.jsonl")
            if not rows:
                continue
            ok = [(a, s) for a, good, s in rows if good]
            axis.scatter([p[0] for p in ok], [p[1] for p in ok], s=3.0, alpha=0.30,
                         color=colour, edgecolors="none")
            attempts, curve, best = [], [], -np.inf
            for attempt, good, score in rows:
                if good:
                    best = max(best, score)
                attempts.append(attempt)
                curve.append(best if best > -np.inf else np.nan)
            axis.plot(attempts, curve, color=colour, lw=1.1, ls=style, label=label)
        axis.axhline(0.0, color="black", lw=0.6, ls=":")
        axis.set_xlabel("candidate index")
        axis.set_title(title)
        axis.tick_params(labelsize=6.5)
        _clean(axis)
    axes[0].set_ylabel("score vs. seed program")
    axes[0].legend(loc="lower right", framealpha=0.9, handlelength=1.6,
                   borderpad=0.25, labelspacing=0.15)
    fig.tight_layout(pad=0.15, w_pad=0.8)
    return _save(fig, "F1_convergence.pdf")


# ---------------------------------------------------------------------- F2 ladder
LADDER = [("NN+LS", "lsonly", "#9aa5b1"),
          ("ILS random", "random", "#55a868"),
          ("ILS worst", "worst", "#2e7d32"),
          ("ILS related", "related", "#dd8452"),
          ("ILS evolved", "llm", "#4c72b0"),
          ("ILS control", "control", "#8172b3")]


def _mean(paths):
    values = []
    for path in paths:
        rows = summarize.read_results(str(path))
        values += [c["gap"] for c in rows.values() if c.get("gap") is not None]
    return float(np.mean(values)) if values else float("nan")


def ladder(found):
    base = found["baselines"]["final"]
    seeds = found["stochastic"]["final"]
    rows = []
    for nice, key, colour in LADDER:
        paths = seeds.get(key, []) if key in ("llm", "control") else [base.get(key)]
        paths = [p for p in paths if p]
        if paths:
            rows.append((nice, _mean(paths), colour))

    # The external reference belongs on the same axis: same metric, same split.
    for nice, rel, colour in (("OR-Tools 10 s", "runs/external_eval/ortools_final.csv", "#b5b5b5"),
                              ("OR-Tools 30 s", "runs/external_eval/ortools_final_30s.csv", "#8a8a8a")):
        path = ROOT / rel
        if path.is_file():
            rows.append((nice, _mean([path]), colour))

    fig, axis = plt.subplots(figsize=(W * 0.82, 2.45))
    y = np.arange(len(rows))[::-1]
    axis.barh(y, [r[1] for r in rows], color=[r[2] for r in rows], height=0.68)
    for yi, (_n, v, _c) in zip(y, rows):
        axis.text(v + 0.08, yi, "%.2f" % (v,), va="center", fontsize=6.5, color=INK)
    axis.set_yticks(y)
    axis.set_yticklabels([r[0] for r in rows], fontsize=6.8)
    axis.set_xlabel("mean gap to the published optimum (%)")
    axis.set_xlim(0, max(r[1] for r in rows) * 1.20)
    axis.tick_params(axis="y", length=0)
    _clean(axis)
    fig.tight_layout(pad=0.15)
    return _save(fig, "F2_ladder.pdf")


# --------------------------------------------------------------------- F3 paired
def paired(found, group="final"):
    seeds = found["stochastic"][group]
    pairs = [("control", "llm", "all seven features"),
             ("control-raw", "llm-raw", "raw distances")]
    usable = [(a, b, t) for a, b, t in pairs if a in seeds and b in seeds]
    if not usable:
        print("  ! F3: no control/llm pair, skipped")
        return None

    fig, axes = plt.subplots(1, len(usable), figsize=(W, 2.5), squeeze=False)
    for axis, (a_key, b_key, title) in zip(axes[0], usable):
        a_means = summarize.per_instance_mean(summarize.load_method(
            [str(p) for p in seeds[a_key]], "gap"))
        b_means = summarize.per_instance_mean(summarize.load_method(
            [str(p) for p in seeds[b_key]], "gap"))
        keys = sorted(set(a_means) & set(b_means))
        xs = [a_means[k] for k in keys]
        ys = [b_means[k] for k in keys]
        stats = summarize.paired({k: b_means[k] for k in keys},
                                 {k: a_means[k] for k in keys})
        lo, hi = 0.0, max(xs + ys) * 1.08
        axis.plot([lo, hi], [lo, hi], color="black", lw=0.6, ls="--", zorder=1)
        axis.scatter(xs, ys, s=11, color="#4c72b0", edgecolors="none", zorder=3)
        axis.set_xlim(lo, hi)
        axis.set_ylim(lo, hi)
        axis.set_xlabel("control gap (%)")
        axis.set_title(title)
        axis.text(0.03, 0.95,
                  "%+.2f$\\pm$%.2f  %dW/%dL/%dT"
                  % (stats["mean"], stats["ci"],
                     stats["wins"], stats["losses"], stats["ties"]),
                  transform=axis.transAxes, fontsize=6.3, va="top", color=INK)
        _clean(axis)
    axes[0][0].set_ylabel("evolved gap (%)")
    fig.tight_layout(pad=0.15, w_pad=0.8)
    return _save(fig, "F3_paired.pdf")


# ------------------------------------------------------------------- F4 ablation
def ablation(runs_dir: Path, groups=("search", "final")):
    fig, axes = plt.subplots(1, len(groups), figsize=(W, 2.2), squeeze=False)
    for axis, group in zip(axes[0], groups):
        table = ablation_table.collect(runs_dir, group)
        labels = list(table)
        means = [_mean(table[k]) for k in labels]
        colours = ["#4c72b0" if k == "all 7 features" else
                   ("#cb181d" if "related" in k else "#9aa5b1") for k in labels]
        y = np.arange(len(labels))[::-1]
        axis.barh(y, means, color=colours, height=0.68)
        for yi, v in zip(y, means):
            axis.text(v + 0.03, yi, "%.2f" % (v,), va="center", fontsize=6.3, color=INK)
        axis.set_yticks(y)
        axis.set_yticklabels([k.replace("without ", "-") for k in labels], fontsize=6.5)
        axis.set_xlabel("mean gap (%)")
        axis.set_xlim(0, max(means) * 1.18)
        axis.set_title("%s (random-weight sampler)" % (group,))
        axis.tick_params(axis="y", length=0)
        _clean(axis)
    fig.tight_layout(pad=0.15, w_pad=0.8)
    return _save(fig, "F4_ablation.pdf")


# ------------------------------------------------------------------- F5 transfer
TRANSFER = [("evolved", "llm", "#4c72b0", "o"),
            ("related", "related", "#dd8452", "D"),
            ("random", "random", "#55a868", "s"),
            ("worst", "worst", "#2e7d32", "^"),
            ("NN+LS", "lsonly", "#9aa5b1", "v")]


def transfer():
    folder = ROOT / "runs" / "transfer_eval"
    fig, axis = plt.subplots(figsize=(W * 0.80, 2.55))
    for nice, key, colour, marker in TRANSFER:
        path = folder / ("%s.csv" % (key,))
        if not path.is_file():
            continue
        rows = summarize.read_results(str(path))
        points = sorted((c["n"], c["gap"]) for c in rows.values() if c.get("gap") is not None)
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        mean = float(np.mean(ys))
        strong = key == "llm"
        axis.scatter(xs, ys, s=11 if strong else 5, marker=marker, color=colour,
                     alpha=0.9 if strong else 0.45, edgecolors="none", zorder=3)
        axis.plot([min(xs), max(xs)], [mean, mean], color=colour,
                  lw=1.3 if strong else 0.7, ls="-" if strong else "--", zorder=2,
                  label="%s (%.2f%%)" % (nice, mean))
    axis.set_xlabel("instance size (cities)")
    axis.set_ylabel("gap to the published optimum (%)")
    axis.legend(loc="upper left", framealpha=0.9, handlelength=1.5,
                borderpad=0.25, labelspacing=0.12)
    _clean(axis)
    fig.tight_layout(pad=0.15)
    return _save(fig, "F5_transfer.pdf")



# ---------------------------------------------------------------- F0 method map
def method_map():
    """Schematic: the frozen skeleton, the single evolvable function, the search."""
    from matplotlib.patches import FancyBboxPatch

    frozen = dict(fc="#efefef", ec="#5f5f5f")
    alive = dict(fc="#dbe6f5", ec="#3f6fa8")
    search = dict(fc="#e8f1e4", ec="#4f7a45")

    fig, ax = plt.subplots(figsize=(W, 3.05))
    ax.set_xlim(0, 102)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def box(x, w, y, h, text, style, fs=5.7, bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.30,rounding_size=0.9",
                                    lw=0.7, **style))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                weight="bold" if bold else "normal", color="#1a1a1a",
                linespacing=1.15)

    def arrow(x1, x2, y):
        ax.annotate("", xy=(x2 - 0.35, y), xytext=(x1 + 0.35, y),
                    arrowprops=dict(arrowstyle="-|>", lw=0.7, color="#3a3a3a",
                                    mutation_scale=6, shrinkA=0, shrinkB=0))

    def cubic(p0, p1, p2, p3, n=80):
        t = np.linspace(0.0, 1.0, n)[:, None]
        return ((1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1)
                + 3 * (1 - t) * t ** 2 * np.array(p2) + t ** 3 * np.array(p3))

    def head(tip, prev, colour, size=4.6):
        """Filled triangle oriented along the curve, with no extra chord."""
        ang = np.degrees(np.arctan2(tip[1] - prev[1], tip[0] - prev[0])) - 90.0
        ax.plot([tip[0]], [tip[1]], marker=(3, 0, ang), markersize=size,
                color=colour, markeredgewidth=0.0, linestyle="none", zorder=6)

    def loop(x_from, x_to, y_box, y_dip, colour="#3a3a3a"):
        # Stop just outside the box: boxes carry a 0.3 rounded pad, so a head drawn
        # on the nominal edge would sit on the border.
        tip = y_box - 1.1
        pts = cubic((x_from, tip), (x_from, y_dip), (x_to, y_dip), (x_to, tip))
        ax.plot(pts[:, 0], pts[:, 1], color=colour, lw=0.7, solid_capstyle="round")
        head(pts[-1], pts[-8], colour)

    def band(y, text):
        ax.text(1.0, y, text, ha="left", va="center", fontsize=6.1, weight="bold",
                color="#2b2b2b", linespacing=1.2)

    # ---- band 1: frozen skeleton -----------------------------------------
    y1, h = 77.0, 12.0
    band(y1 + h / 2, "skeleton\n(frozen)")
    steps = ["NN tour", "2-opt /\nOr-opt", "remove\n$k=10$", "cheapest\ninsertion",
             "2-opt /\nOr-opt", "accept if\n$\\leq$"]
    xs, w, gap = 21.0, 11.4, 2.2
    for i, text in enumerate(steps):
        x = xs + i * (w + gap)
        box(x, w, y1, h, text, alive if i == 2 else frozen)
        if i:
            arrow(xs + (i - 1) * (w + gap) + w, x, y1 + h / 2)
    last_x = xs + (len(steps) - 1) * (w + gap)
    remove_x = xs + 2 * (w + gap)
    loop(last_x + w / 2, remove_x + w / 2, y1, y1 - 13.0)
    ax.text((last_x + remove_x) / 2 + w / 2, y1 - 6.5,
            "repeat $T=100$, keep the best tour", ha="center", va="center",
            fontsize=5.6, color="#3a3a3a")

    # ---- band 2: the evolvable function ----------------------------------
    y2 = 44.0
    band(y2 + h / 2, "evolved\n(only this)")
    x2 = [21.0, 39.0, 51.5, 77.0]
    w2 = [15.5, 9.5, 23.0, 22.0]
    box(x2[0], w2[0], y2, h, "7 feature\narrays", frozen)
    arrow(x2[0] + w2[0], x2[1], y2 + h / 2)
    box(x2[1], w2[1], y2, h, "divide\nby $\\bar d$", frozen)
    arrow(x2[1] + w2[1], x2[2], y2 + h / 2)
    box(x2[2], w2[2], y2, h, "destroy_priority\n(features)", alive, bold=True)
    arrow(x2[2] + w2[2], x2[3], y2 + h / 2)
    box(x2[3], w2[3], y2, h, "top-$k$ cities\nremoved", frozen)
    ax.text(x2[2] + w2[2] / 2, y2 - 5.5, "the only evolvable function", ha="center",
            va="center", fontsize=5.6, color="#3f6fa8", style="italic")
    # dashed "zoom in" link, entering the evolved box slightly left of centre
    zoom = np.array([[remove_x + w * 0.72, y1 - 1.0], [x2[2] + 4.0, y2 + h + 1.3]])
    ax.plot(zoom[:, 0], zoom[:, 1], color="#3f6fa8", lw=0.6, ls=(0, (2.2, 1.8)))
    head(zoom[-1], zoom[0], "#3f6fa8", size=4.2)

    # ---- band 3: the search around it ------------------------------------
    y3 = 13.0
    band(y3 + h / 2, "search")
    x3, w3 = [21.0, 36.5, 56.0, 68.5, 85.0], [13.0, 17.0, 10.0, 14.0, 12.0]
    labels = ["prompt", "deepseek-flash\n(1 call)", "program", "sandbox\n+ cache", "score"]
    for i, (x, ww, text) in enumerate(zip(x3, w3, labels)):
        box(x, ww, y3, h, text, search)
        if i:
            arrow(x3[i - 1] + w3[i - 1], x, y3 + h / 2)
    loop(x3[-1] + w3[-1] / 2, x3[0] + w3[0] / 2, y3, y3 - 13.0, colour="#4f7a45")
    ax.text((x3[0] + x3[-1] + w3[-1]) / 2, y3 - 6.5,
            "4 islands, signature clusters, Boltzmann $t=0.1$", ha="center",
            va="center", fontsize=5.6, color="#4f7a45")

    _save(fig, "F0_method.pdf")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = ROOT / "runs"
    found = make_tables.discover(str(runs))
    method_map()
    convergence(runs)
    ladder(found)
    paired(found)
    ablation(runs)
    transfer()
    return 0


if __name__ == "__main__":
    sys.exit(main())
