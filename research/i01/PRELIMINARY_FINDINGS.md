# What survives a change of repair procedure?

**Development result.** Strong improvement opportunities coexist with largely portable group choices. At size eight, reusing the multi-start PP choice under PBS cost nothing on 42 of 48 states. Six costly transfers occurred on two layouts. In the other direction there were rare, much larger losses. An exact calculation on a maze shows that the preferred group can reverse simply by varying the number of independent priority orders tried, with no change in geometry or feedback quality.

[Decision](STEP2_DECISION.md) · [How each measure is constructed](EXPERIMENT_PROTOCOL.md) · [Interpretation limits](FAILURE_ANALYSIS.md)

![Paired losses at eight across both stages and all development scenarios](figures/switch.png)

PP8 below means prioritized planning with the best of eight independent random priority orders. PBS is partial-order priority-based search. The numbers are travel steps saved or lost across the whole fleet on one decision. Average the four scenarios and two stages within each layout, then weight the six layouts equally. Brackets for measured means are descriptive 95% family bootstrap intervals. Bounds on optimal improvement have a different meaning and are identified explicitly. All feasible states enter even when a solver finds nothing. There happened to be no primary menu on which every PBS proposal earned zero.

## A · Headroom

Even a hindsight choice among the first eligible proposals of seven conventional rules left **27.48 steps** [9.92, 47.71] below the best PBS intervention at size eight. It left 19.48 [10.17, 28.17] at four. Thirty-six of the 48 size-eight menus had a strictly positive gap. The equivalent PP8 differences were 25.36 and 18.00. This is evidence that the permission set matters. It is an upper opportunity for choosing among these alternatives. It does not establish an advantage over conventional evaluation of multiple alternatives.

| Mean PBS gain | Four robots | Eight robots |
|---|---:|---:|
| First uniform group | 0.83 | 1.83 |
| First sample from high-delay robots | 3.58 | 5.50 |
| First tabu walk | 33.67 | 40.85 |
| First delay-weighted walk | 14.27 | 33.92 |
| First intersection group | 1.31 | 8.46 |
| First fresh adaptive proposal | 18.60 | 11.83 |
| Hindsight best of seven first proposals, including highest-delay group | 40.21 | 55.90 |
| Best PBS group in full menu | 59.69 | 83.38 |

The first admissible group per rule uses a top-delay fallback when no exact-size proposal exists. The adaptive row starts with equal weights. [Full native adaptive and TACKLE trajectories](BASELINE_REPRODUCTION.md) are the stronger policy checks. The size-eight gap shrank from 35.58 early to 19.38 after adaptive optimization. It remained positive on average in all six layouts. [Per-state results](tables/states.csv) · [Family means](tables/pooled_families.csv).

![Opportunity over the first conventional choices, transfer and ceiling uncertainty](figures/headroom.png)

## B and C · Which ranking differences matter?

| Layout | Best PBS gain | Gap over best first proposal | PP8 → PBS loss | PBS → PP8 loss | Estimated cost of one common choice |
|---|---:|---:|---:|---:|---:|
| Paris | 224.88 | 68.88 | 0 | 0 | 0 |
| Empty | 31.88 | 8.88 | 0 | 0 | 0 |
| Random | 23.25 | 10.00 | 0 | 0 | 0 |
| Warehouse | 134.38 | 51.75 | 0 | 0 | 0 |
| Room | 32.75 | 6.38 | 1.00 | 8.23 | 0.375 |
| Maze | 53.13 | 19.00 | 2.25 | 3.84 | 1.125 |

Eight robots, eight states per row. The last column uses pooled PP scores and gives equal weight to the two solvers. The transfer columns use independent PP evaluation. The largest opportunities arise on Paris and warehouse, where the measured choice transfers perfectly. Hard selection and solver dependence are empirically separable.

At eight, 2.56% of within-menu pairs reversed strict order on average. Only 1.18% reversed with both differences greater than one. The primary winners differed on seven states. Six lost positive PBS gain and five lost over one step. Mean PP8 → PBS loss was 0.059% of remaining delay and 0.014% of total plan cost, averaging state-level percentages. At four, 0.098% of pairs strictly reversed and one winner switch cost eight steps. No reversal frequency should be interpreted as evidence of preference learning.

## D · Independent transfer and noise

| Quantity | Four robots | Eight robots |
|---|---:|---:|
| PP8 → PBS loss | 0.167 [0, 0.500] | 0.542 [0, 1.292] |
| PBS → PP8 loss | 0.164 [0, 0.492] | 2.013 [0, 4.758] |
| Absolute same-PP8 cost difference, original A/B picks evaluated on E | 0 | 0 |
| Absolute same-PP8 difference rotating which panel evaluates | 0.055 | 0.037 |
| Leaving out one layout, range of forward mean | 0 to 0.20 | 0.20 to 0.65 |
| Leaving out one layout, range of reverse mean | 0 to 0.197 | 0.769 to 2.416 |

[Intervals and deletion checks](tables/pooled_summary.csv) · [Rotated panels](tables/restart.csv) · [Stage-specific intervals](tables/states_summary.csv).

A and B selected the same groups throughout the primary PP8 comparison. This does not establish zero stochastic uncertainty. Reassigning E as a selection panel sometimes changes choices. On the first room layout after TACKLE, the reverse estimate was even negative. Selection and evaluation were kept separate throughout.

At eight the early forward and reverse means were 0.875 and 3.396. Later they were 0.208 and 0.630. Room scenario 3 alone contributed 56.625 of the 96.625 summed reverse steps. [Fresh evaluation](tables/remeasured.csv) with 128 independent PP8 batches per distinct chosen group reduced that example to 44.88 and raised the overall reverse mean to 2.12 [0, 4.39]. An identical choice has paired difference zero under any common draw. These extra labels test the originally selected groups. They do not verify that selection was optimal.

## E · How much common knowledge is available?

For size four, exact PP order distributions and deterministic PBS shared a maximizer on 47/48 states. The average cost of one common choice was 0.012 steps. At eight the pooled estimates gave a common maximizer on 43/48 states and a group within one step of both best gains on 44/48. The estimated equal-weight loss was **0.250** [0, 0.625]. Choosing a common group on A plus PBS and evaluating it against independent B and E gave 0.245 [0, 0.620]. In-sample maxima at eight are noisy. The agreement of averages cannot certify individual common winners.

A specific transfer can be expensive even when the optimal compromise is cheap. On later room scenario 3, PBS tied on two useful alternatives. Its default tied choice lost nine steps on PP8 evaluation. An alternative could preserve PBS quality while serving PP better. Breaking PBS ties with A reduces the overall estimated reverse loss from 2.013 to 1.810. This is a sensitivity check using PP information, not a proposed deployment policy.

## F · Fundamental opportunity

| Quantity over the same 48 states | Four | Eight |
|---|---:|---:|
| Groups certified optimal | 825/871 | 661/911 |
| Menus with proven maximum gain | 34/48 | 21/48 |
| Fraction of pairs strictly ordered by bounds, averaged by state | 56.3% | 67.5% |
| Bounds on mean best attainable menu gain | 59.79 to 65.00 | 83.48 to 99.69 |
| Best PBS gain | 59.69 | 83.38 |
| Best PP8 gain, order distribution or pooled estimate | 58.55 | 79.96 |
| Possible extra gain over best PBS | 0.10 to 5.31 | 0.10 to 16.31 |
| Extra gain over estimated best PP8 | 1.24 to 6.45 | 3.52 to 19.72 |

These intervals arise from solver certificates, without sampling uncertainty. The PP8 comparisons at eight additionally depend on estimated expectations. An incomplete CBS run can admit a much better group. Allowing any candidate whose upper endpoint reaches the largest lower endpoint gives a conservative range of 0.04 to 10.04 for the mean PBS loss incurred by choosing a truly optimal group at eight. Tight claimed equality between solver power and attainable gain would be unjustified. [Group-level bounds](tables/groups.csv) · [Proof audit](VERIFIER_AUDIT.md).

## G · Does a poor first choice last?

A positive number means that the switched choice retains higher total cost. Continuations use one independent PP8 batch for the realized first PP action, so the reverse starting mean differs from the eight-batch evaluation above.

| Direction | Immediate fork | After 128 adaptive attempts | After 128 replayed attempts |
|---|---:|---:|---:|
| PP8 → PBS | 0.542 | 1.604 [−0.25, 5.06] | 2.708 [0, 6.50] |
| PBS → PP8 | 1.521 | −0.750 [−4.50, 2.25] | −1.979 [−11.13, 5.19] |

[Paired endpoints](tables/follow.csv) · [Family breakdown](tables/follow_families.csv) · [Full trajectories for the repeated case](tables/witness_paths.csv).

On maze scenario 1 the ten-step forward loss was still positive after 128 attempts under four seeds. Final adaptive losses were 22, 85, 21 and 33. Replaying the untreated parent's future groups and orders yielded 116, 13, 71 and 72. On maze scenario 3 a four-step initial loss became +30 with adaptive continuation and −99 with fixed replay. A later room decision started tied and ended at +28 under adaptive continuation. The direction and magnitude depend on later reservations and search. These cases support path dependence. They do not establish a reliable downstream penalty.

## An explanatory observation worth testing

![Exhaustive restart curve and later trajectory effects on the first maze](figures/witness.png)

For two groups on the first maze state, the solver that acts on an intervention changes its value through the distribution of reachable outcomes. Group 3 always improves and tops out at 51. Group 12 offers up to 62 under deterministic PP but has zero gain under 88.75% of orders. The expected best-of-r ranking of these two groups reverses at **42 starts**. In a different maze state at size four the switch runs the other way with respect to PBS. More starts cause PP to select a group that PBS handles worse. [Exact evidence and counterarguments](FAILURE_ANALYSIS.md#two-opposite-restart-effects).
