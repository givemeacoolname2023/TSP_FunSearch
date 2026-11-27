## Method comparison (final group)

| method | seeds | mean gap | std across seeds | worst instance |
|---|---|---|---|---|
| llm@40 | 1 | +2.12% | 0.00% | +4.81% |
| llm@150 | 1 | +2.41% | 0.00% | +4.89% |
| ctl@40 | 3 | +2.13% | 0.23% | +4.81% |
| ctl@150 | 1 | +2.21% | 0.00% | +4.89% |

| instance | llm@40 | llm@150 | ctl@40 | ctl@150 |
|---|---|---|---|---|
| ts225 | +0.00% | +0.00% | +0.00% | +0.00% |
| tsp225 | +1.61% | +1.61% | +1.62% | +1.61% |
| pr226 | +0.50% | +0.50% | +0.43% | +0.50% |
| gil262 | +0.88% | +0.97% | +1.00% | +1.05% |
| pr264 | +3.44% | +3.59% | +2.56% | +3.78% |
| a280 | +4.81% | +4.89% | +4.81% | +4.89% |
| pr299 | +0.95% | +2.78% | +1.42% | +0.74% |
| lin318 | +3.05% | +3.17% | +3.05% | +3.21% |
| rd400 | +2.33% | +2.62% | +1.99% | +1.85% |
| fl417 | +2.44% | +2.44% | +2.31% | +2.31% |
| pr439 | +2.34% | +3.22% | +3.08% | +3.53% |
| pcb442 | +2.64% | +2.77% | +2.53% | +2.56% |
| d493 | +2.55% | +2.83% | +2.84% | +2.65% |

### Paired: llm@150 vs ctl@150  (difference = llm@150 - ctl@150; negative means llm@150 better)

- instances compared: **13**
- mean difference: **+0.21%**
- 95% CI of the mean difference: ±0.33%
- standard deviation of the differences: 0.61%
- llm@150 better on **4**, ctl@150 better on **5**, ties **4**
- verdict: **inconclusive**

### Paired: llm@40 vs ctl@40  (difference = llm@40 - ctl@40; negative means llm@40 better)

- instances compared: **13**
- mean difference: **-0.01%**
- 95% CI of the mean difference: ±0.21%
- standard deviation of the differences: 0.38%
- llm@40 better on **6**, ctl@40 better on **6**, ties **1**
- verdict: **inconclusive**
