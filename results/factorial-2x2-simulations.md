# ParadoxBox 2x2 factorial: effect size by budget

100 worlds per rule pool, 3 pools, 300 worlds per cell, the same worlds in every cell.
Paired: one row of worlds uses the same rule, world seed and noise stream in all four cells.
v4 is the proposed version; default, small and v3 exist. The settings were fixed before this ran.

| Design | default (0.50 / 2000) | small (0.50 / 1000) | v3 (0.35 / 2000) | v4 (0.35 / 1000) |
|---|---|---|---|---|
| no experiments | 5% / 0.131 | 5% / 0.131 | 5% / 0.127 | 5% / 0.127 |
| differing only | 45% / 0.520 | 44% / 0.510 | 44% / 0.517 | 39% / 0.466 |
| one at a time, both | 95% / 0.938 | 79% / 0.790 | 81% / 0.804 | 52% / 0.553 |
| adaptive | 100% / 0.976 | 99% / 0.969 | 98% / 0.951 | 91% / 0.883 |

Each cell: the share of worlds in which the submitted rule is exactly right, then the mean `overall` score.

## By rule pool

### pool_a

| Design | default (0.50 / 2000) | small (0.50 / 1000) | v3 (0.35 / 2000) | v4 (0.35 / 1000) |
|---|---|---|---|---|
| no experiments | 3% / 0.031 | 3% / 0.031 | 3% / 0.039 | 3% / 0.039 |
| differing only | 16% / 0.229 | 15% / 0.220 | 15% / 0.261 | 13% / 0.251 |
| one at a time, both | 91% / 0.902 | 85% / 0.802 | 70% / 0.721 | 46% / 0.471 |
| adaptive | 100% / 0.975 | 100% / 0.974 | 99% / 0.953 | 91% / 0.885 |

### pool_b

| Design | default (0.50 / 2000) | small (0.50 / 1000) | v3 (0.35 / 2000) | v4 (0.35 / 1000) |
|---|---|---|---|---|
| no experiments | 3% / 0.225 | 3% / 0.225 | 3% / 0.215 | 3% / 0.215 |
| differing only | 100% / 0.977 | 99% / 0.957 | 99% / 0.952 | 86% / 0.815 |
| one at a time, both | 98% / 0.959 | 79% / 0.791 | 86% / 0.844 | 56% / 0.590 |
| adaptive | 100% / 0.977 | 99% / 0.969 | 97% / 0.943 | 89% / 0.873 |

### pool_c

| Design | default (0.50 / 2000) | small (0.50 / 1000) | v3 (0.35 / 2000) | v4 (0.35 / 1000) |
|---|---|---|---|---|
| no experiments | 8% / 0.136 | 8% / 0.136 | 8% / 0.129 | 8% / 0.129 |
| differing only | 18% / 0.355 | 18% / 0.354 | 18% / 0.338 | 18% / 0.331 |
| one at a time, both | 96% / 0.954 | 73% / 0.778 | 88% / 0.848 | 53% / 0.598 |
| adaptive | 100% / 0.976 | 99% / 0.964 | 99% / 0.958 | 94% / 0.889 |

## What each design bought

| Design | default | small | v3 | v4 |
|---|---|---|---|---|
| no experiments | - | - | - | - |
| differing only | 8 x 250 = 2000 | 8 x 124 = 992 | 8 x 250 = 2000 | 8 x 124 = 992 |
| one at a time, both | 16 x 124 = 1984 | 10 x 100 = 1000 | 16 x 124 = 1984 | 10 x 100 = 1000 |
| adaptive | 8 x 250 = 2000 | 8 x 124 = 992 | 8 x 250 = 2000 | 8 x 124 = 992 |

## Margins in each cell, over all pools

| Comparison | default | small | v3 | v4 |
|---|---|---|---|---|
| adaptive over no experiments | +95% / +0.845 | +95% / +0.838 | +94% / +0.824 | +87% / +0.755 |
| adaptive over one at a time, both | +5% / +0.038 | +20% / +0.179 | +17% / +0.147 | +40% / +0.330 |
| one at a time, both over no experiments | +90% / +0.808 | +74% / +0.659 | +77% / +0.677 | +47% / +0.425 |
| differing only over no experiments | +40% / +0.389 | +39% / +0.379 | +39% / +0.390 | +34% / +0.338 |

Each cell: the difference in the exactly-right share, then in the mean `overall`.
