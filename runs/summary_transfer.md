## Method comparison (transfer group)

| method | seeds | mean gap | std across seeds | worst instance |
|---|---|---|---|---|
| lsonly | 1 | +4.05% | 0.00% | +6.93% |
| random | 1 | +4.00% | 0.00% | +6.93% |
| worst | 1 | +4.04% | 0.00% | +6.93% |
| related | 1 | +3.59% | 0.00% | +6.16% |
| llm | 1 | +3.56% | 0.00% | +5.77% |

| instance | lsonly | random | worst | related | llm |
|---|---|---|---|---|---|
| u574 | +4.07% | +3.91% | +4.07% | +3.15% | +3.35% |
| rat575 | +4.34% | +4.33% | +4.34% | +4.05% | +3.96% |
| p654 | +0.44% | +0.37% | +0.44% | +0.36% | +0.30% |
| d657 | +3.40% | +3.40% | +3.40% | +3.08% | +2.51% |
| u724 | +3.95% | +3.95% | +3.95% | +3.43% | +3.19% |
| rat783 | +3.96% | +3.80% | +3.80% | +3.25% | +3.33% |
| pr1002 | +4.69% | +4.69% | +4.69% | +4.13% | +3.95% |
| u1060 | +4.19% | +4.15% | +4.19% | +3.22% | +3.81% |
| vm1084 | +3.67% | +3.67% | +3.67% | +3.04% | +3.12% |
| pcb1173 | +4.79% | +4.55% | +4.79% | +4.16% | +4.10% |
| d1291 | +3.08% | +3.02% | +3.08% | +2.92% | +2.86% |
| rl1304 | +6.93% | +6.93% | +6.93% | +6.16% | +5.77% |
| rl1323 | +4.51% | +4.51% | +4.51% | +4.38% | +4.38% |
| nrw1379 | +4.01% | +4.01% | +4.01% | +3.77% | +3.64% |
| fl1400 | +4.27% | +4.20% | +4.27% | +3.31% | +3.91% |
| u1432 | +4.95% | +4.80% | +4.95% | +4.09% | +4.33% |
| fl1577 | +2.15% | +2.15% | +2.15% | +2.07% | +1.84% |
| d1655 | +3.49% | +3.49% | +3.49% | +3.31% | +3.22% |
| vm1748 | +3.69% | +3.69% | +3.69% | +3.40% | +3.39% |
| u1817 | +5.32% | +5.21% | +5.32% | +5.07% | +4.96% |
| rl1889 | +5.11% | +5.11% | +5.11% | +4.96% | +4.78% |

### Paired: llm vs related  (difference = llm - related; negative means llm better)

- instances compared: **21**
- mean difference: **-0.03%**
- 95% CI of the mean difference: ±0.12%
- standard deviation of the differences: 0.27%
- llm better on **14**, related better on **6**, ties **1**
- verdict: **inconclusive**

### Paired: llm vs random  (difference = llm - random; negative means llm better)

- instances compared: **21**
- mean difference: **-0.44%**
- 95% CI of the mean difference: ±0.11%
- standard deviation of the differences: 0.26%
- llm better on **21**, random better on **0**, ties **0**
- verdict: **llm is better with 95% confidence**
