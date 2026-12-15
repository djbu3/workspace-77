# What breaks the tempting explanations?

The first four examples have [order ranks and per-agent costs](results/adverse_examples.csv) and complete path references in [the packed archive](results/panel/). Order ranks start at zero. Numbers are in unit time steps.

## 1. A locally better exchange makes the fleet worse

On warehouse1-early, size eight, group 9, compare orders beginning 35, 185 and 185, 35. Keep the rest at 4, 11, 52, 107, 200, 227. Robot 185 owns the target. The empty-prefix diagnostic favors its going first. The traveler can detour for 16 while the crossing otherwise delays 185 by 36.

| Planning order | Cost of 35 | Cost of 185 | Pair cost | Cost of 11 | Fleet gain |
|---|---:|---:|---:|---:|---:|
| 35 then 185 | 113 | 112 | 225 | 85 | 28 |
| 185 then 35 | 129 | 76 | 205 | 127 | 6 |

The pair saves 20. Robot 11 loses 42. Every other cost is unchanged. Both solutions complete. A locally correct prediction fails without any tie, cutoff or infeasibility. This is a particularly strong counterexample to applying a local cost comparison directly to a group.

## 2. An earlier prefix removes the bypass

Use the same warehouse group and put 4 and 11 first. Compare 35, 185 with 185, 35 and keep the remaining order fixed. Traveler-first saves 32. Owner-first cannot route 35 after 185 settles at 77. The empty-prefix comparison's finite detour no longer describes that prefix. In this group 2,370 nonempty-prefix exchanges cost at least 20 in the opposite direction to the initial prediction. These are dependent contexts, many from the same physical conflict.

## 3. A different conflict replaces the target crossing

In maze2-early, size eight, group 15, the initial pair 14 and 54 appears to favor 54 going first with a 40-tick lag and two-step detour. After prefix 15, 23, 34 the pair instead has a transit conflict. With suffix 40, 25, 51, putting 14 first saves 78 and putting 54 first saves 46. Robot 14 lengthens from 111 to 143. Robot 54 costs 133 either way. All other costs are identical. The initial description ceased to apply before the pair was planned.

## 4. A zero can hide a fully feasible repair

In maze1-early group 12 compare 45, **26, 58**, 5, 37, 50, 56, 25 with 45, **58, 26**, 5, 37, 50, 56, 25. Both obey the three pair prerequisites. Both finish. The second violates the extra disjunction. Costs of 26, 5 and 37 rise by 25, 25 and 33. The signed difference is 83 steps. Accepted gains fall from 62 to 0 because a repair costing 21 more than the incumbent is rejected. Treating zero as a measured routing obstruction would invent a failure.

## 5. Conditioning on order can create an apparent preference

In group 3, the unpaired difference between the mean gain when 3 precedes 44 and the mean gain with the opposite order is −6.711. All 5,040 adjacent swaps of those two robots have effect zero. Relative order selects different distributions of their positions among the other six. An observational difference can look informative even for a robot that has no adjacent influence on gain. Conversely, putting 4 before 35 helps in 4,242 matched cases and hurts in 798. A best-order prerequisite can be a bad universal choice. [Per-pair ledger](results/witness_swaps.csv).

## 6. A local effect can coexist with cheap solver transfer

The city and warehouse layouts show 117,600 and 119,490 size-eight exchanges of magnitude at least 20. Both have zero exact PP8 versus PBS common-choice cost across every state. The random layout has just 5,452 such exchanges but one disagreement of the exact optimal sets. The candidate that wins a menu need not be the one with a dramatic response. The distribution of margins against competing groups is essential.

## 7. Complete order enumeration cannot establish a joint optimum

On maze2-late size eight group 1, all 40,320 PP orders score zero and PBS exhausts its priority tree. The restricted CBS gain interval still spans 0 to 6. A feasible unchanged incumbent is already known. Exhaustion of the tested decision space does not prove a stronger joint solver could never improve this group.

## 8. Crossovers disappear

In Maze 2, tie setting 2 makes group 5 the PP winner across the audited restart range. Matched PBS achieves 84 on it. The original 43-step loss vanishes. Fixed geometry, the same legal moves and the same scoring convention permit a different scientific story when the low-level choice among equal-length paths changes. This is evidence against a universal threshold.
