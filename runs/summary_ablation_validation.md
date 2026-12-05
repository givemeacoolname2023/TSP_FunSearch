## Method comparison (validation group)

| method | seeds | mean gap | std across seeds | worst instance |
|---|---|---|---|---|
| all 7 features | 3 | +1.13% | 0.03% | +4.62% |
| without gap | 3 | +1.14% | 0.05% | +4.73% |
| without saving | 3 | +1.10% | 0.07% | +5.14% |
| without related | 3 | +2.07% | 0.09% | +6.43% |
| without density | 3 | +1.13% | 0.11% | +4.59% |
| without angle | 3 | +1.11% | 0.12% | +4.87% |
| without pos | 3 | +1.17% | 0.05% | +4.84% |

| instance | all 7 features | without gap | without saving | without related | without density | without angle | without pos |
|---|---|---|---|---|---|---|---|
| eil101 | +0.00% | +0.00% | +0.00% | +0.26% | +0.00% | +0.00% | +0.00% |
| lin105 | +0.19% | +0.17% | +0.11% | +1.40% | +0.19% | +0.22% | +0.19% |
| pr107 | +0.10% | +0.20% | +0.10% | +0.62% | +0.20% | +0.30% | +0.20% |
| pr124 | +0.00% | +0.00% | +0.00% | +1.24% | +0.00% | +0.00% | +0.00% |
| bier127 | +0.84% | +0.61% | +0.65% | +1.05% | +0.54% | +0.42% | +0.74% |
| ch130 | +2.13% | +2.03% | +1.72% | +3.88% | +2.44% | +2.23% | +2.29% |
| pr136 | +4.62% | +4.73% | +5.14% | +6.43% | +4.59% | +4.87% | +4.84% |
| pr144 | +0.00% | +0.00% | +0.13% | +1.28% | +0.13% | +0.00% | +0.00% |
| ch150 | +0.61% | +0.61% | +0.61% | +0.70% | +0.61% | +0.61% | +0.61% |
| kroA150 | +2.55% | +3.15% | +2.45% | +4.49% | +2.59% | +2.36% | +3.16% |
| kroB150 | +2.22% | +1.70% | +1.96% | +3.74% | +1.90% | +1.62% | +1.97% |
| pr152 | +0.46% | +0.49% | +0.34% | +1.67% | +0.34% | +0.64% | +0.46% |
| u159 | +1.50% | +1.50% | +1.48% | +1.52% | +1.48% | +1.52% | +1.48% |
| rat195 | +1.19% | +1.45% | +1.51% | +2.21% | +1.26% | +1.41% | +1.42% |
| d198 | +0.37% | +0.48% | +0.24% | +1.03% | +0.48% | +0.31% | +0.24% |
| kroA200 | +0.43% | +0.40% | +0.43% | +0.79% | +0.42% | +0.40% | +0.45% |
| kroB200 | +1.94% | +1.92% | +1.91% | +2.87% | +1.96% | +2.01% | +1.91% |

### Paired: all 7 features vs without gap  (difference = all 7 features - without gap; negative means all 7 features better)

- instances compared: **17**
- mean difference: **-0.02%**
- 95% CI of the mean difference (paired t, df=16): ±0.12%
- standard deviation of the differences: 0.22%
- all 7 features better on **6**, without gap better on **6**, ties **5**
- verdict: **inconclusive**

### Paired: all 7 features vs without saving  (difference = all 7 features - without saving; negative means all 7 features better)

- instances compared: **17**
- mean difference: **+0.02%**
- 95% CI of the mean difference (paired t, df=16): ±0.11%
- standard deviation of the differences: 0.21%
- all 7 features better on **3**, without saving better on **9**, ties **5**
- verdict: **inconclusive**

### Paired: all 7 features vs without related  (difference = all 7 features - without related; negative means all 7 features better)

- instances compared: **17**
- mean difference: **-0.94%**
- 95% CI of the mean difference (paired t, df=16): ±0.32%
- standard deviation of the differences: 0.63%
- all 7 features better on **17**, without related better on **0**, ties **0**
- verdict: **all 7 features is better with 95% confidence**

### Paired: all 7 features vs without density  (difference = all 7 features - without density; negative means all 7 features better)

- instances compared: **17**
- mean difference: **+0.00%**
- 95% CI of the mean difference (paired t, df=16): ±0.08%
- standard deviation of the differences: 0.15%
- all 7 features better on **7**, without density better on **6**, ties **4**
- verdict: **inconclusive**

### Paired: all 7 features vs without angle  (difference = all 7 features - without angle; negative means all 7 features better)

- instances compared: **17**
- mean difference: **+0.01%**
- 95% CI of the mean difference (paired t, df=16): ±0.11%
- standard deviation of the differences: 0.22%
- all 7 features better on **8**, without angle better on **5**, ties **4**
- verdict: **inconclusive**

### Paired: all 7 features vs without pos  (difference = all 7 features - without pos; negative means all 7 features better)

- instances compared: **17**
- mean difference: **-0.05%**
- 95% CI of the mean difference (paired t, df=16): ±0.10%
- standard deviation of the differences: 0.19%
- all 7 features better on **6**, without pos better on **5**, ties **6**
- verdict: **inconclusive**
