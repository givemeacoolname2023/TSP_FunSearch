## Method comparison (final group)

| method | seeds | mean gap | std across seeds | worst instance |
|---|---|---|---|---|
| llm@40c | 3 | +2.31% | 0.17% | +4.73% |
| control@40c | 3 | +2.12% | 0.24% | +4.89% |
| related | 1 | +2.27% | 0.00% | +4.77% |
| ortools@10s | 1 | +3.34% | 0.00% | +6.44% |
| ortools@30s | 1 | +3.03% | 0.00% | +6.35% |

| instance | llm@40c | control@40c | related | ortools@10s | ortools@30s |
|---|---|---|---|---|---|
| ts225 | +0.00% | +0.00% | +0.00% | +0.88% | +0.88% |
| tsp225 | +1.61% | +1.63% | +1.58% | +3.24% | +2.76% |
| pr226 | +0.48% | +0.46% | +0.74% | +1.33% | +1.33% |
| gil262 | +1.08% | +0.98% | +1.47% | +5.80% | +3.87% |
| pr264 | +3.71% | +2.54% | +3.92% | +4.80% | +4.80% |
| a280 | +4.73% | +4.89% | +4.77% | +1.67% | +0.70% |
| pr299 | +2.34% | +1.55% | +1.65% | +4.55% | +4.55% |
| lin318 | +3.15% | +3.04% | +3.09% | +3.05% | +3.05% |
| rd400 | +2.33% | +1.79% | +2.04% | +2.76% | +2.44% |
| fl417 | +2.47% | +2.29% | +2.38% | +2.36% | +2.36% |
| pr439 | +2.71% | +2.73% | +3.07% | +6.44% | +6.35% |
| pcb442 | +2.63% | +2.64% | +2.49% | +2.03% | +1.87% |
| d493 | +2.84% | +3.06% | +2.36% | +4.49% | +4.49% |

### Paired: llm@40c vs ortools@10s  (difference = llm@40c - ortools@10s; negative means llm@40c better)

- instances compared: **13**
- mean difference: **-1.03%**
- 95% CI of the mean difference: ±1.06%
- standard deviation of the differences: 1.95%
- llm@40c better on **9**, ortools@10s better on **4**, ties **0**
- verdict: **inconclusive**

### Paired: llm@40c vs ortools@30s  (difference = llm@40c - ortools@30s; negative means llm@40c better)

- instances compared: **13**
- mean difference: **-0.72%**
- 95% CI of the mean difference: ±1.03%
- standard deviation of the differences: 1.89%
- llm@40c better on **9**, ortools@30s better on **4**, ties **0**
- verdict: **inconclusive**
