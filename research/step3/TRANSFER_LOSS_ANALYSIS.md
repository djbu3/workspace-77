# Ranking, copying and sharing are different questions

**Verdict.** The two procedures sometimes benefit from different groups. The mean quality cost of insisting on one good group is small. The large number of measured orders does not resolve how frequently this matters on other layouts.

## Reconstructing the stochastic comparison

[Independent code](src/decision.py) reads the raw path lengths and split draw references. In each of A, B and E it averages eight maxima from batches of eight independent uniform PP orders with replacement. A and B select groups. E evaluates selections without reusing its draws for selection. Fixed PBS is deterministic. Ties maximize the archived score-independent state/group hash. The comparison to the original CSV runs only after constructing the results.

The original size-eight PP → PBS loss reproduces at **0.5417**, with the seeded layout resampling interval [0, 1.2917]. The reverse loss is **2.0130** [0, 4.7578]. The average loss of a group selected for equal A and PBS weights and then evaluated on E and PBS is **0.2448** [0, 0.6198]. The in-sample pooled estimate is 0.2500. The first estimate selects by A and evaluates on PBS. The reverse uses the E difference between the B winner and PBS winner. The A and B winners agree on all 48 size-eight states. Rotating which split is evaluated gives an absolute same-solver difference of 0.03733 on average.

Agreement between two estimates can miss a rare event. The selected A score exceeds the same group's E score by 0.568 on average, with a maximum of 29. Full enumeration finds a different exact PP winner from A on two size-eight menus. The exact shortfalls are 0.00547 on room2-late and 0.05101 on random1-late. The exact forward mean falls by 1/48 because of the latter. The exact reverse loss on room3-early is 41.411, compared with Step 2's initial 56.625 and subsequent 44.88 estimate. Exact values remove order sampling noise, including bias from selecting noisy maxima. They do not remove bias from selecting these problems or the PP convention.

## Exact PP8 versus fixed PBS

For each candidate I calculated the exact expected best gain of eight orders. The two shortfalls are each solver’s best menu value minus its value on that candidate. Minimize the **larger** of the two shortfalls for the best worst-case common decision. Separately minimize their arithmetic mean for comparison to Step 2. A common decision within tolerance t exists exactly when the minimum worst shortfall is at most t. All decisions use integer count comparisons, including threshold boundaries.

| Measure across 48 primary snapshots | Four robots | Eight robots |
|---|---:|---:|
| Strictly opposite preferences, mean fraction of all menu pairs | 0.098% | 2.690% |
| Opposite by more than one step on both sides | 0.043% | 1.307% |
| PP choice executed by PBS, mean loss | 0.167 | 0.521 |
| PBS choice executed by PP, mean loss | 0.026 | 2.055 |
| Minimum mean shortfall | 0.012 | 0.251 |
| Minimum worst shortfall, averaged | 0.024 | 0.501 |
| Shared choice within 0 / 1 / 2 / 5 steps | 47 / 47 / 48 / 48 | 42 / 44 / 44 / 46 |

At eight, 30 menus have a strict reversal and 18 have one exceeding one step on both sides. Pooled over 8,258 pairs there are 240 strict reversals among 6,363 comparable pairs. The main proportions first give each snapshot equal weight. Eight hash-selected winners differ, six menus have disjoint sets of optimal choices. On room2-late and room3-late the PBS tie choice incurs PP losses of 0.777 and 8.688 that a different tied winner avoids. Over all PBS ties the mean reverse loss can vary from 1.858 to 2.438.

| Eight-robot menu with disjoint optima | PP group | PBS group | Loss to PBS | Loss to PP | Best shared group | Its worst shortfall |
|---|---:|---:|---:|---:|---:|---:|
| maze1-early | 3 | 12 | 10 | 31.047 | 3 | 10 |
| maze2-late | 6 | 4 | 3 | 5.192 | 6 | 3 |
| maze3-early | 13 | 6 | 4 | 7.568 | 13 | 4 |
| maze4-early | 10 | 5 | 1 | 3.893 | 10 | 1 |
| room3-early | 10 | 0 | 6 | 41.411 | 10 | 6 |
| random1-late | 2 | 10 | 1 | 0.051 | 10 | 0.051 |

At four the sole disjoint case is random4-early. PP prefers 13, PBS prefers 6 and the common worst shortfall is 1.147. [All groups with robot identities and gains](results/menu_groups.csv) · [Every minimax choice and both shortfalls by restart count](results/menu_curve.csv) · [Per-state results](results/states.csv). These shared choices use full menu knowledge. Their existence does not give an agent a way to recognize them before acting.

![Swap frequency and minimum common loss by layout](figures/layouts.png)

## Sensitivity and independent units

| PP starts at eight robots | Copy PP to PBS | Copy PBS to PP | Mean minimum worst loss | Within one step |
|---:|---:|---:|---:|---:|
| 1 | 8.042 | 4.768 | 2.463 | 36/48 |
| 2 | 0.813 | 2.767 | 0.541 | 44/48 |
| 8 | 0.521 | 2.055 | 0.501 | 44/48 |
| 32 | 0.542 | 0.716 | 0.336 | 44/48 |
| 64 | 0.479 | 0.220 | 0.090 | 46/48 |
| 128 | 0.292 | 0.097 | 0.021 | 48/48 |

Copying can become worse while sharing becomes easier. A source-optimal group is a discontinuous selection. Near the 19-start switch in [Maze 2](REPRODUCTION_RESULTS.md) this distinction is worth 43 target steps.

I averaged the eight snapshots in each layout, then the six layouts. Across all 46,656 ordered resamples of six whole layouts, the central 95% ranges for the exact size-eight forward, reverse and minimax means are [0.021, 1.250], [0.001, 4.175] and [0.001, 1.250]. Omitting one layout gives [0.175, 0.625], [1.194, 2.466] and [0.151, 0.601]. A small positive lower endpoint is sensitive to a one-step random-layout event. These are composition diagnostics on a purposive sample, with one layout per family. They do not establish statistical significance in a target population. [Exact and seeded resampling](results/uncertainty.csv) · [Layout means](results/layouts8.csv).

## Later optimization

[Pairwise continuations](results/continuations.csv) reproduce the immediate difference and 128-attempt cost from existing traces. Identical branch hashes imply zero for a deterministic continuation at a fixed seed. For PP → PBS the mean signed difference at 128 is +1.604 under adaptive continuation and +2.708 under fixed future actions. Adaptive continuation turns the maze4-early difference into −63. The four maze1-early seeds retain +22, +85, +21 and +33. Those seeds are repeated trajectories on one problem. For the reverse direction the corresponding mean differences are −0.750 and −1.979. Different post-repair paths allow different future states even with fixed later priorities. The evidence supports possible persistence and sign changes. It does not show persistent fleet-wide losses or any transfer of learned representations.
