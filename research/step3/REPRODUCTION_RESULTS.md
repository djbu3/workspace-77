# Reconstructing the two restart reversals

**Verdict.** Both thresholds are correct under the archived deterministic route convention, independent uniform total orders and retention of the best feasible improvement. The first also holds over the complete menu in this audit. A change in route ties changes both conclusions. The thresholds describe these specific frozen problems.

## What is fixed

For a menu of a given size the state, starts, goals, legal moves, incumbent cost, scoring convention and all outside routes are identical across solvers on a given group. Different groups necessarily free different robots. The two first-maze groups each free eight of 60 robots on `maze-32-32-2`, random scenario 1. Their original group costs differ. Comparing improvements is valid because each is subtracted from the same fleet cost of 4,657.

I mapped the local permutation indices to the sorted global IDs and decoded route references in **group order**, independent of priority order. I compared all archived outcomes to a replay with the incumbent cutoff removed. All available path prefixes and accepted gains matched. The audit then enumerated every other group on every primary menu, including previously unsampled priorities. The [two originals](../i01/raw/witness/) were selected after Step 2. Enumeration resolves order sampling error conditional on a fixed planner. It adds no new layouts.

## Maze 1

| Gain | Orders in group 3 | Orders in group 12 |
|---|---:|---:|
| 0 | 0 | 35,784 |
| 4 | 0 | 552 |
| 5 | 0 | 616 |
| 6 | 0 | 1,768 |
| 10 | 1,536 | 0 |
| 12 | 2,384 | 0 |
| 18 | 424 | 0 |
| 20 | 1,032 | 0 |
| 21 | 816 | 0 |
| 23 | 1,312 | 0 |
| 28 | 6,720 | 0 |
| 29 | 248 | 0 |
| 31 | 648 | 0 |
| 32 | 1,624 | 0 |
| 34 | 1,176 | 0 |
| 35 | 4,592 | 0 |
| 39 | 3,360 | 0 |
| 40 | 728 | 0 |
| 42 | 1,176 | 0 |
| 43 | 2,464 | 0 |
| 50 | 3,360 | 0 |
| 51 | 6,720 | 0 |
| 61 | 0 | 1,184 |
| 62 | 0 | 416 |
| Total | 40,320 | 40,320 |

The probabilities are the counts divided by 40,320. Zero has probability 0 for group 3 and 88.75% for group 12. Group 3 reaches 51 in one sixth of orders. Group 12 reaches 62 in 1.032% and 61 or better in 3.968%. See [exact frequencies and probabilities](results/probability.csv), [signed gains and blocked orders](results/raw_hist.csv) and [per-group curves](results/expectations.csv). Every zero is retained.

Let `c` count orders at or below a gain and `p` count orders strictly below it. Of `N^m` equally likely ordered sequences of m draws with replacement, exactly `c^m − p^m` have that maximum. I summed gain times this integer over levels. Winners and ties are compared using integer numerators. This avoids floating-point equality at high restart counts. The expectation is over repeated repairs of the same state. Replacing the incumbent between draws would change the question.

| Independent starts | Group 3 | Group 12 | Best of all 21 groups |
|---:|---:|---:|---:|
| 1 | 35.06667 | 2.82520 | 3 |
| 8 | 49.87316 | 18.82580 | 3 |
| 32 | 50.99636 | 46.04398 | 3 |
| 41 | 50.99938 | 50.81824 | 3 |
| 42 | 50.99949 | 51.24701 | 12 |
| 64 | 50.99999 | 57.35797 | 12 |

The original evidence established a **two-group** comparison. The new [whole-menu enumeration](results/menu_curve.csv) finds group 3 first for every integer from 1 to 41, then 12 through 128. This is a menu optimum, with no claim about other subsets or arbitrary feasible schedules. CBS certifies 51 for group 3. The best verified gain of group 12 is 62 with upper bound 153. Controlled PBS gives 51 and 61. The [independent implementation](results/independent_pbs.csv) gives 51 and 62.

![Exact PP restart curves and the Maze 2 margin](figures/restarts.png)

## Maze 2

All 18 size-four groups have 24 orders apiece. [Complete distributions](results/probability.csv) use `maze2-early` and tie 0. Group 5 has 13 zeros, two 36s, five 38s, one 52 and three 84s. Group 6 has twelve 14s, four 30s and eight 81s. Group 9 wins at one draw. Group 6 wins from two through 18 and group 5 from 19 through 128.

| Starts | PP gain of 5 | PP gain of 6 | Difference 5 − 6 | Winner | PBS gain on winner | PBS loss | Smallest worst loss |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 69.435212 | 78.947559 | −9.512347 | 6 | 81 | 0 | 0 |
| 18 | 80.580498 | 80.965430 | −0.384932 | 6 | 81 | 0 | 0 |
| 19 | 81.030146 | 80.976964 | 0.053182 | 5 | 38 | 43 | 0.053182 |
| 20 | 81.419807 | 80.984648 | 0.435160 | 5 | 38 | 43 | 0.435160 |
| 21 | 81.757645 | 80.989768 | 0.767878 | 5 | 38 | 43 | 0.767878 |
| 22 | 82.050676 | 80.993180 | 1.057496 | 5 | 38 | 43 | 1.057496 |
| 32 | 83.512968 | 80.999882 | 2.513086 | 5 | 38 | 43 | 2.513086 |
| 64 | 83.993662 | 81.000000 | 2.993662 | 5 | 38 | 43 | 2.993662 |

**What 0.053 means.** At 19 starts it is the cost under PP of keeping group 6 instead of switching. The change in the winning PP value from 18 to 19 starts is 0.064715. These are different comparisons. The target loss of 43 is real, about 0.98% of the fleet cost of 4,392. Both controlled and external PBS reproduce the 38 versus 81 contrast. The exact source preference is strict and extremely close. Reporting only the 43 exaggerates the need for separate recommendations. One common choice gives up under one step through 21 draws. At 32 starts there remains a 2.51-step conflict between objectives.

## Attempts to break the result

[Eight tie conventions](src/replay.cpp) apply the dihedral symmetries of up, left, right, down to expansion priority while keeping every location and cost fixed. The original SIPP path reuse rule remains in effect. The settings are dependent perturbations. They do not estimate a probability over implementations.

| Tie IDs | Maze 1 pair crossover | Maze 2 full menu | Maze 2 PBS at 19, with matched ties |
|---|---:|---|---|
| 0, 1, 4, 5 | 42 | 9 → 6 → 5 at 1, 2, 19 | 38 vs best 81 |
| 2, 3, 6, 7 | 68 | 5 wins from the first draw through 128 | 84 vs best 84 |

For Maze 1 only the canonical convention has full-menu PP enumeration in this sensitivity study. [PP-only perturbations](results/restart_sensitivity.csv) freeze PBS at its canonical values. [Matched PBS perturbations](results/pbs_sensitivity.csv) rerun each target menu. Sampling distinct orders without replacement replaces integer powers by binomial coefficients. It preserves the canonical Maze 1 pair threshold and moves the Maze 2 switch to 14. Only 24 distinct draws exist there. This control shows why the sampling contract matters.

The scientific result is a discontinuous choice under a tiny source margin, conditional on a planner. The maximum-of-samples identity itself explains no geometry. [Trajectory evidence](PRIORITY_ORDER_MECHANISM.md) tests a more specific explanation.
