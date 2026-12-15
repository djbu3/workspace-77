# Attempts to explain away the result

The clearest positive evidence is conditional on particular frozen problems. Several ways of turning it into a general learning claim fail.

## Two opposite restart effects

**First maze, eight robots.** The PP8 choice was group 3, a high-delay sample with IDs 3, 4, 7, 14, 29, 35, 44 and 46. The PBS choice was group 12, a delay-weighted walk with IDs 5, 25, 26, 37, 45, 50, 56 and 58. Test both over all 40,320 orders under the same deterministic low-level rules. [Group 3](raw/witness/group3.json.xz) · [Group 12](raw/witness/group12.json.xz).

| Quantity | Group 3 | Group 12 |
|---|---:|---:|
| Orders with no accepted improvement | 0 | 35,784 |
| Highest PP gain | 51 | 62 |
| Orders reaching that highest gain | 6,720 | 416 |
| Expected one-order gain | 35.07 | 2.83 |
| Expected best of eight | 49.87 | 18.83 |
| Expected best of 32 | 51.00 | 46.04 |
| Expected best of 64 | 51.00 | 57.36 |
| Controlled PBS | 51 | 61 |
| CBS gain bounds after more proof work | 51 to 51 | 62 to 153 |

Group 12 also saves 61 under 1,184 orders. Its high outcome is difficult to reach with a random order. It is still valuable to another planner. For each gain level, the fraction of orders at or below that level raised to the number of independent starts gives the probability that even the best draw stays at or below it. Subtract adjacent cumulative probabilities and weight by the gain. This yields the [exact conditional expectation curve](tables/witness_curve.csv) without noise from sampling orders. The first integer restart count at which group 12 beats group 3 is 42. Only these two winners were exhaustively expanded. The threshold is pair-specific. A remaining upper bound of 153 means even the best PP order need not be globally optimal for that group.

**Second maze, four robots.** Here all groups in the menu have full order distributions. Group 5 has gains 0, 36, 38, 52 and 84 with frequencies 13, 2, 5, 1 and 3 among 24. Group 6 has gains 14, 30 and 81 with frequencies 12, 4 and 8. At eight starts the means are 69.44 versus 78.95. At 32 they are 83.51 versus 81.00. The whole-menu PP choice changes to group 5 at 19 starts. Both controlled and independent PBS return 38 for group 5 and 81 for group 6. Increasing PP capability therefore **creates a 43-step loss under PBS**. The switch helps PP's own expectation by only about 2.51 steps at 32. [Every size-four winner](tables/four_exact.csv) · [Implementation challenges](tables/challenges.csv).

The first example switches toward the PBS choice. The second switches away. This rules out a simple claim that enough restarts always make teacher labels portable. The calculation is elementary and conditional on the low-level tie convention. It is useful evidence of a mechanism, without constituting a new algorithm or a general law.

## Competing explanations

| Threat | Attempt to invalidate | Result and remaining uncertainty |
|---|---|---|
| Weak random priority | Compare against best-of-eight, three deterministic priority rules and exact order distributions at four. | At eight, delay, longest and shortest first gave mean forward losses 4.85, 21.15 and 4.35. An eight-start source lost 0.54. Much apparent dependence can come from weak order choices. The two exhaustive cases survive averaging. |
| Stochastic estimation | A, B and E panels are disjoint, with a repeated-measure control and fresh targeted evaluation. | Across primary size-eight states the A and B winners agreed. Rotations yield a 0.037-step average absolute same-solver difference. On room3-early the original reverse loss fell from 56.625 to 44.88 with 128 new batches. An exact magnitude from the original eight batches would be misleading. |
| Implementation weakness | Compare with [author PP and PBS](tables/foreign.csv) on each first scenario and rerun PBS on discrepant states. | Both PBS implementations agree on the costly first maze, second maze restart, random4 and room3 examples up to modest size differences. For the one-step maze4 case the target-minus-source contrast becomes −1. The later room2 loss becomes zero. A returned result depends on priority graph and path ties. |
| Proposal bias | Keep the same stored gains while changing the eligible pool. | At eight, forward mean losses were 0.542 for all groups, 0.417 without nested additions, 0.292 for the two walk generators, 0.250 for Unified-generated groups only, 1.479 for non-walk groups and 0.375 for the five simple groups. Menu size and origin change together. [Restrictions](tables/menus.csv). |
| Selection bias | Include every frozen state. Use all groups for frequencies. Mark targeted replays separately. | All 24 base problems initialized. None of the primary menus was entirely unrewarding. This study cannot estimate prevalence in nearly solved fleets. The first 4 of 25 scenarios and these six layouts are a convenience sample. Exact-only filtering would preferentially keep easier subproblems. |
| Near ties and arbitrary winners | Check the cost of a common choice, one-step indifference, and alternate tie-breaking. | At eight only five states lost over one forward step. A near-best shared choice existed in 44. A PBS choice tied on PBS quality can still lose nine on PP evaluation. A disagreement count alone obscures this distinction. |
| Neighborhood size | Compare four and eight, and matched nested groups. | Only one primary size-four switch cost PBS anything. The eight-robot panel has more consequential switches. None of 144 matched expansions reduced PBS gain or contradicted monotone attainable opportunity. The additional robots were high-delay choices, and most full-menu groups are not nested. Larger sizes remain untested for the full crossover. |
| Initial quality or history | Compare earlier and later states on identical starts and goals. Add native EECBS and TACKLE endpoints. | Six EECBS states showed zero PP8 transfer losses at both sizes. On six [TACKLE states](tables/stronger.csv) the two size-eight forward losses were 19 and 9. A second independent source sample removes the 19 and retains the 9. All six had a within-one common group. No uniform persistence across initializers. |
| Incomplete optimization | Keep intervals, check independent root bounds, verify output paths and challenge selected CBS certificates. | A gain reversal among completed PP and PBS proposals does not require CBS to finish. Only 21/48 eight-robot menus have a certified best. The amount left beyond PBS could be much larger than its smallest verified shortfall. |
| Map dependence | Weight each family equally, remove one at a time and examine raw scenario effects. | Four families showed zero immediate primary size-eight loss in both directions. Maze and room account for the positive effects. Narrow passages could explain rare good orders. Congestion, path length and agent density are also different. No attribution to topology is established. |
| Later state visitation | Couple adaptive seeds and replay the same future groups and priorities. | The first maze loss persisted under four seeds with both policies. Maze3 changed sign between the two continuations. Fixed future actions still permit different paths. There is no estimate of a stable fleet-wide penalty. |

## Implementation failures that changed the investigation

1. **Inadequate search guard.** Space-time A* initially hit the low-level cap on 421 of 4,124 orders of random1-early. The first five [diagnostics](raw/panels/) include 6,543 such limits. Bounding orders by incumbent quality and collapsing time after the last moving reservation did not fix Paris. On the first two Paris states, 52 of 67 groups still could not complete the independent root. Every parent supplied a feasible witness. This ruled out treating those failures as impossibility. We retained [all 22 bounded diagnostics](raw/cross/), then repeated the primary design with safe intervals and a higher limit. No primary SIPP root hit the cap. Safe intervals and the guard changed together. This is a repair of the measurement process, not an isolated performance comparison between low-level planners.
2. **Cost parsing.** InitLNS reports the collision-repair phase separately from the outer optimization. [check_native.py](src/check_native.py) selects the final LNS line and verifies the raw path file. The earlier parsing assertions reflected the wrong line. No state was discarded.
3. **Time truncation.** Fifteen whole-trajectory runs needed extensions to match 512 attempts. Keep city4-late at its original 275-attempt frozen snapshot. Dropping it and rebalancing families leaves forward and reverse loss unchanged. The size-eight first-rule gap increases from 27.48 to 29.12.
4. **Misleading scalar and an empty filter.** A PBS timeout reported an apparent 946-step improvement. The upstream caller correctly catches it. The strict NNS mask chose slot zero on all eight initial states. [Verifier](VERIFIER_AUDIT.md) and [baseline discrepancies](BASELINE_REPRODUCTION.md) detail both observations.

## What would overturn the leading interpretation?

If new independent layouts with comparable delays show no consequential disagreement, the current result should be narrowed to case studies about ordering. If changing search ties or using another competent repair implementation removes the reversals, the appropriate conclusion is implementation sensitivity. If a single conventional choice nearly always suffices even when individual rankings vary, learning solver-specific choices lacks a convincing benefit. If order distributions repeatedly predict where common choices fail after matching topology, initial delay, menu and group size, a mechanistic study would have a stronger basis.
