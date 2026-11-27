## Method comparison (search group)

| method | seeds | mean gap | std across seeds | worst instance |
|---|---|---|---|---|
| llm@40 | 1 | +0.57% | 0.00% | +2.42% |
| llm@150 | 1 | +0.57% | 0.00% | +2.42% |
| ctl@40 | 3 | +0.62% | 0.05% | +2.42% |
| ctl@150 | 1 | +0.57% | 0.00% | +2.42% |

| instance | llm@40 | llm@150 | ctl@40 | ctl@150 |
|---|---|---|---|---|
| eil51 | +0.23% | +0.23% | +0.23% | +0.23% |
| berlin52 | +0.00% | +0.00% | +0.00% | +0.00% |
| st70 | +0.74% | +0.74% | +0.99% | +0.74% |
| eil76 | +1.12% | +1.12% | +1.12% | +1.12% |
| pr76 | +0.95% | +0.95% | +0.95% | +0.95% |
| rat99 | +0.08% | +0.00% | +0.08% | +0.08% |
| kroA100 | +0.00% | +0.00% | +0.04% | +0.00% |
| kroB100 | +0.26% | +0.26% | +0.26% | +0.26% |
| kroC100 | +0.63% | +0.63% | +0.96% | +0.63% |
| kroD100 | +2.42% | +2.42% | +2.42% | +2.42% |
| kroE100 | +0.42% | +0.48% | +0.44% | +0.42% |
| rd100 | +0.00% | +0.00% | +0.00% | +0.00% |

### Paired: llm@150 vs ctl@150  (difference = llm@150 - ctl@150; negative means llm@150 better)

- instances compared: **12**
- mean difference: **-0.00%**
- 95% CI of the mean difference: ±0.02%
- standard deviation of the differences: 0.03%
- llm@150 better on **1**, ctl@150 better on **1**, ties **10**
- verdict: **inconclusive**

### Paired: llm@40 vs ctl@40  (difference = llm@40 - ctl@40; negative means llm@40 better)

- instances compared: **12**
- mean difference: **-0.05%**
- 95% CI of the mean difference: ±0.06%
- standard deviation of the differences: 0.11%
- llm@40 better on **4**, ctl@40 better on **0**, ties **8**
- verdict: **inconclusive**
