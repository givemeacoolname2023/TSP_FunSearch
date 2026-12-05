# FunSearch for the Travelling Salesman Problem

Applying FunSearch to the TSP. Everything except one function is **frozen**: a standard
iterated-local-search (ILS) skeleton — nearest-neighbour construction, `T = 100` destroy/repair
rounds with `k = 10`, cheapest-insertion repair, 2-opt/Or-opt (at most four rounds), accept if not
worse — and the only evolvable part is `destroy_priority(features)`, which decides **which cities
the destroy step removes** from seven features of the tour.

The search proposes programs with `deepseek-flash`, scores them in a subprocess sandbox and samples
parents from four islands (signature clusters, Boltzmann temperature 0.1). Candidates are ranked by
their mean relative improvement over the seed program on the 12 search instances, with a fixed
evaluation seed and a code-hash cache. A 40-candidate run costs about 1.7 x 10^5 tokens.

## The four questions and their answers

| Q | Question | Answer |
| - | -------- | ------ |
| Q1 | Does the evolved operator beat the seed program (random removal)? | **Yes** — 1.05 gap points better on the final split, significant (12/0/1) |
| Q2 | Does it beat the best hand-written operator (`related`)? | **No** — it ties it (+0.04 ± 0.19, 5/7/1) |
| Q3 | Does it beat a random linear-weight search over the same seven features? | **No** — +0.19 ± 0.24 (5/7/1), no evidence the model adds anything |
| Q4 | Does it transfer zero-shot to instances several times larger? | **Yes** — best of five methods at 5.7–18.9x the training size; beats random removal on all 21 instances |

Q1–Q3 are answered on the final split with paired tests; Q4 on the transfer split.

## Results

### Final split (13 instances, 225–493 cities, mean gap to the published optimum)

| method            | design layer                   | mean gap       |
| ----------------- | ------------------------------ | -------------- |
| `control`         | random weights, free features  | 2.12 % ± 0.24  |
| `llm-raw`         | evolved, raw distance units    | 2.25 % ± 0.00  |
| `related`         | destroy operator               | 2.27 %         |
| `llm`             | evolved, free features         | 2.31 % ± 0.17  |
| `control-raw`     | random weights, raw units      | 2.32 % ± 0.06  |
| `worst`           | destroy operator               | 2.86 %         |
| `random`          | destroy operator, seed program | 3.36 %         |
| `lsonly`          | NN construction + local search | 3.54 %         |
| `cheapest-ins-ls` | constructor + local search     | 5.27 %         |
| `farthest-ins-ls` | constructor + local search     | 5.39 %         |
| `nearest-ins-ls`  | constructor + local search     | 5.80 %         |
| `farthest-ins`    | constructor only               | 9.72 %         |
| `cheapest-ins`    | constructor only               | 18.66 %        |
| `nearest-ins`     | constructor only               | 23.15 %        |
| OR-Tools, 10 s    | external reference             | 3.34 %         |
| OR-Tools, 30 s    | external reference             | 3.03 %         |

Sorted best to worst. `±` is the standard deviation across the three seeds and applies only to the
four searched or sampled methods (`llm`, `llm-raw`, `control`, `control-raw`); the hand-written
methods are deterministic and the OR-Tools rows are a single run per time limit (10 s and 30 s per
instance, against the 2–7 s the ILS needs), so they are a contextual reference rather than a
like-for-like competitor. The evolved operator beats random destruction by about one gap point, but
is statistically indistinguishable from the strongest hand-written operator (`related`) and from a
random search over the same features at the same budget (`control`).

![Mean gap of the methods on the final split](runs/figures/F2_ladder_paper.png)

*Local search is worth 12–15 gap points, the choice of destroy operator about one, and the evolved
operator ends up level with the hand-written `related` operator and with the random-weight control.*

### Transfer split (21 instances, 574–1889 cities, zero-shot)

| method          | mean gap |
| --------------- | -------- |
| `llm`           | 3.56 %   |
| `related`       | 3.59 %   |
| `random`        | 4.00 %   |
| `worst`         | 4.04 %   |
| `lsonly`        | 4.05 %   |

Paired over the 21 instances, `llm` beats `random` by 0.44 points (21/0/0) and ties `related`
(-0.03 ± 0.12, 14/6/1). Individual gaps run from 0.30 % to 5.77 % and show only a weak association
with instance size (Pearson r = 0.39). Only five methods and one program each were run on this
split.

### Ablations and sensitivity

* **Leave-one-out features** (random-weight sampler, three seeds). Removing `related` costs 0.85
  points on the final split (+0.85 ± 0.49, 12/0/1), 1.52 on search and 0.94 on validation; the other
  five ablatable features move the gap by at most 0.21. `noise` is never ablated: the seed program
  reads only noise, so removing it would change what a score of zero means. The "all 7 features" row
  is the `control` of the table above, not `llm`.
* **Budget.** 40 -> 150 candidates (3.75x, 6.9 x 10^5 tokens), single seed: `llm` moves from 2.12 %
  to 2.41 % and `control` from 1.87 % to 2.21 %, leaving the ranking unchanged (+0.21 ± 0.37).
* **Normalisation.** Dropping the scale-free normalisation does not hurt (2.25 % against 2.31 %,
  three seeds each): the raw programs re-derive a scale themselves, two with `tanh` and one with a
  z-score.

### Exact-optimality check

On eight random instances of 12–20 cities, solved exactly with Held–Karp, every ILS variant matched
the optimum (8/8), while the single-pass baselines matched it on 7/8 (`lsonly`) and 6/8
(`nearest-ins-ls`). This checks that the skeleton reproduces a provable optimum; it is not evidence
that the implementation is correct in general.

## Environment

```
Python 3.9+         (tested on 3.9.13)
numpy>=1.20, requests>=2.25, matplotlib>=3.5
```

```powershell
pip install -r requirements.txt
```

Only the LLM search calls a paid API. Everything else (baselines, evaluation, transfer, external
solver, certification, tables, figures) runs offline.

## Quick start (no API key needed)

```powershell
python -m funsearch_tsp.run --skeleton ils --mock --n-programs 5 --train eil51
```

`--mock` replaces the LLM with a deterministic stand-in, so this verifies the installation in a few
seconds and costs nothing. It writes a run directory under `runs/`.

## Reproducing every result in the report

Set the key first (only steps 2–4 need it):

```powershell
copy .env.example .env      # then put your DEEPSEEK_API_KEY into .env
```

| #  | What                            | Command                                                                                   | Output                                | Time / cost              |
| -- | ------------------------------- | ----------------------------------------------------------------------------------------- | ------------------------------------- | ------------------------ |
| 1  | 10 baselines x 3 splits         | `python tools\eval_baselines.py --group search validation final --work-dir runs\baselines` | `runs\baselines\<split>\*.csv`        | ~15 min, free            |
| 2  | LLM operator, seeds 0-2         | `python -m funsearch_tsp.run --skeleton ils --n-programs 40 --seed 0 --tag ils_s0`        | `runs\<ts>_ils_s0\best_destroy.py`    | 397 s, 174k tokens each  |
| 3  | Random-weight control, seeds 0-2 | step 2 plus `--sampler random-linear --tag ctl0`                                          | same layout                           | ~2.5 min per seed, free  |
| 4  | Raw-distance variants           | steps 2-3 plus `--features-scale raw`                                                     | same layout                           | as above                 |
| 5  | Score a program on one split    | `python -m funsearch_tsp.solve --program runs\<ts>_ils_s0\best_destroy.py --group final --csv runs\<ts>_ils_s0\final.csv` | `<split>.csv`            | 10–70 s                  |
| 6  | Summary tables                  | `python tools\make_tables.py`                                                             | `runs\summary_<split>.md`             | seconds                  |
| 7  | Ablation table                  | `python tools\ablation_table.py --all-splits`                                              | `runs\summary_ablation_<split>.md`    | seconds                  |
| 8  | Zero-shot transfer              | `python tools\eval_transfer.py --group transfer`                                           | `runs\transfer_eval\*.csv`            | ~10 min, free            |
| 9  | External solver                 | `python tools\eval_external.py --solver ortools --group final --time-limit 10`             | `runs\external_eval\ortools_final.csv`| ~3 min                   |
| 10 | Exact certification             | `python tools\certify_small.py --sizes 12 14 16 18 20 --instances-per-size 2`              | `runs\certify\`                       | seconds                  |
| 11 | Figures                         | `python tools\plot_figures.py` and `python tools\make_report_figures.py`                   | `runs\figures\*.png`, report PDFs     | seconds                  |
| 12 | Work / budget table             | `python tools\measure_work.py`                                                             | `runs\table_work.md`                  | ~1 min                   |

Reproducing the full study costs about **1.76M tokens** in total (1.08M for the six LLM runs plus
0.69M for the 150-candidate budget probe) and roughly **45 minutes** of CPU time; everything except
steps 2 and 4 is free.

## Repository layout

```
funsearch_tsp/
  run.py                 search loop: islands, Boltzmann sampling, candidate loop
  skeleton_ils.py        frozen ILS skeleton, the 7 features, 3 built-in operators
  skeleton.py            stage-1 greedy skeleton (kept for the ablation history)
  construct.py           3 insertion constructors, with and without local search
  skeletons.py           skeleton registry
  evaluate.py            scoring (improvement over the seed program)
  sandbox.py             subprocess sandbox + code-hash result cache
  prompt.py              prompt construction
  llm.py                 DeepSeek client / random-weight sampler / mock sampler
  programs_database.py   islands and signature clusters
  tsp.py                 TSPLIB parser (EUC_2D only)
  solve.py               evaluate one program or one baseline on a split
tools/
  build_dataset.py       select TSPLIB instances and freeze the four splits
  eval_baselines.py      run the 10 baselines over one or more splits
  eval_transfer.py       zero-shot evaluation on the 574-1889 city split
  eval_external.py       OR-Tools baseline under a fixed time limit
  certify_small.py       Held-Karp optimum vs every method on 12-20 city instances
  make_tables.py         summary_<split>.md from the CSVs
  ablation_table.py      leave-one-out feature table (exact run-tag matching)
  summarize.py           paired statistics: means, std across seeds, paired t CI, win/loss/tie
  plot_figures.py        exploratory PNG figures for the README
  make_report_figures.py print-size vector PDFs for the LaTeX report
  measure_work.py        per-method work accounting (budget matching)
runs/
  summary_<split>.md     headline tables, per split
  summary_ablation_*.md  leave-one-out tables
  transfer_eval/         per-instance CSVs for the transfer split
  external_eval/         OR-Tools CSVs
  certify/               Held-Karp certificate and report
  figures/               PNGs used by this README
tsp_files/               63 TSPLIB instances (EUC_2D) + data/split.json
docs/, pdf/              LaTeX report and study notes (git-ignored)
```

## Data

63 symmetric TSPLIB instances, **0.8 MB total**, committed directly — no download script is needed.
Only instances declaring `EDGE_WEIGHT_TYPE : EUC_2D` are accepted; any other convention raises an
error instead of being mis-evaluated.

The splits in `tsp_files/data/split.json` are frozen before any search:

| split      | instances | cities  | used for                                    |
| ---------- | --------- | ------- | ------------------------------------------- |
| search     | 12        | 51–100  | selecting the program inside the search     |
| validation | 17        | 101–200 | development only, never for selection       |
| final      | 13        | 225–493 | evaluated once, after all searches finished |
| transfer   | 21        | 574–1889| zero-shot test only, no program written there |

## Statistical conventions

Comparisons are **paired per instance**: seeds are averaged within an instance first, so the unit of
independence is the instance (n = 13 on the final split, n = 21 on transfer), not the seed. The
reported interval is a 95% confidence interval of the mean difference using Student's *t* with
n − 1 degrees of freedom (2.179 at n = 13, 2.086 at n = 21), together with win/loss/tie counts,
where a tie means identical gaps to four decimals. A difference counts as significant only when the
interval excludes zero. All ILS variants share `T`, `k`, the repair and the local search.

## Things that are easy to misread

* **Two different `k`.** `--k 2` is how many parent programs each island samples per generation; the
  ILS constant `k = 10` is how many cities the destroy step removes. `report.md` prints the former
  (`islands: 4, k = 2`).
* **Three kinds of "seed".** `--seed` controls the search trajectory (three seeds mean three
  independent searches producing three different programs); the evaluation itself uses a fixed
  internal seed, so a given program always produces the same tours; and the *seed program* is the
  trivial `return features["noise"]` operator that FunSearch starts from and that defines score 0.
* **`related` needs a negative weight.** It is a distance, so small = related; the interface removes
  the `k` largest scores. The built-in baseline is literally `return -features["related"]`.
* **Caching.** The code-hash cache removes repeated *execution*, never a repeated *generation* — a
  duplicate program still costs one API call, which is logged.
* **The ablation baseline is the control.** The leave-one-out table runs with the random-weight
  sampler, so its "all 7 features" row is `control` (2.12 %), not `llm` (2.31 %).
* **The budget probe is single-seed.** Its 2.12 % / 1.87 % numbers are seed 0, not the three-seed
  averages of the headline table.

## Limitations

The random-weight control draws **linear** weights only, so a non-linear program found by the LLM
would not be matched by it; the normalisation ablation covers the three main splits but not transfer;
the budget probe uses one seed per budget; the transfer test uses one program per method; the
benchmark is TSPLIB on a single machine. No neural (AM/POMO) or dedicated (LKH) solver was run, so
the only external reference is OR-Tools under a fixed time limit.
