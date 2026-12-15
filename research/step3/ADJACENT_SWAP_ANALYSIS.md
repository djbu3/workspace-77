# Which priority relations matter?

**Verdict.** The proposed four conditions and high-gain split are exact descriptions under the original ties. The first three alone classify uncapped completion. Goal occupation explains many large changes across layouts. Strict precedence rules miss numerous successful orders in the wider sample.

## The complete Maze 1 group 12 truth table

I reconstructed orders before receiving the post-hoc rules in the brief. Let `a < b` mean robot a plans first relative to b. The denominator is 40,320, including blocked attempts. These findings describe the same evidence used for discovery.

| Event | Exact condition, cumulative from the preceding row | Count | Errors |
|---|---|---:|---:|
| Complete when allowed to exceed the incumbent | 26 < 5 and 56 < 25 and 45 < 58 | 5,040 | 0 |
| Positive gain | Also 26 < 58 or 37 < 58, with at least one required | 4,536 | 0 |
| Gain 61 or 62 | Also 37 < 56 | 1,600 | 0 |
| Gain 62 | Also 26 < 37 and (5 < 37 or 5 < 58) | 416 | 0 |

The remaining 2,936 positives have gains 4, 5 or 6. Gain is 4 if 37 precedes 26. Otherwise it is 6 if 5 precedes 37 or 58, and 5 in the other cases. The [full rule test](results/rule_tests.csv) scores all 40,320 correctly. The fourth condition separates 504 physically completed but detrimental repairs. Their raw gains are −21, −30, −32, −44, −62 or −114. Step 2 had pruned these along with genuinely blocked prefixes. No conjunction of pair precedences alone describes positive gain here. Even requiring every precedence shared by positive orders predicts 504 false positives.

In group 3, 4 before 35 and 44 before both 7 and 14 characterizes all 6,720 orders gaining 51. This top-level condition survives every tested grid tie. Group 12's completion rule also survives. Under ties 2, 3, 6 and 7 the positive rule makes 2,856 mistakes, the ≥61 rule makes 592, and the full gain description makes 3,024. See [necessary pairs](results/necessary_pairs.csv) and [signed counts](results/raw_hist.csv).

## Every 37 and 56 adjacent exchange

Collapse the two neighbors into one item, permute the seven items, then compare both internal orders. This yields 5,040 matched edges. There is no change of suffix or prefix order. The suffix routes can change.

| 37 before 56 | 56 before 37 | Pairs | Δ cost of 37 | Δ cost of 56 | Δ cost of 25 | Other five individual cost changes |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | 4,452 | Mixed or missing | Mixed or missing | Mixed or missing | Unassigned routes remain missing |
| 61 | 4 | 294 | +61 | −2 | −2 | All zero |
| 61 | 5 | 98 | +60 | −2 | −2 | All zero |
| 62 | 6 | 196 | +60 | −2 | −2 | All zero |

All 588 consequential pairs complete both ways. The [per-order ledger](results/critical_swaps.csv) reports every individual change, waits, first touches, first divergences, prefix identities and fresh solver results. Robot 37 takes two extra moves plus 58 or 59 extra waits. Its first divergence occurs at tick 48 in 294, at 49 in 280 and at 50 in 14. Robot 56 first changes at tick 107 and robot 25 at tick 81 in every consequential pair. The **earliest difference anywhere** belongs to 26 in 294, 5 in 98 and 37 in 196. Equal-cost paths for 5 or 26 can diverge earlier in simulated time even though those robots are planned later. [Spatial cause and interventions](PRIORITY_ORDER_MECHANISM.md).

The standard tie convention gives 588 large effects, the other class of ties gives 315. Recomputing the 1,176 selected priority lists in reverse evaluation order with no prefix reuse gives the identical SIPP paths. Fresh space-time A* preserves 294 large losses. In 231 more pairs 37 still loses at least 60, but both orders later stall. In 63 pairs both stop before the pair can finish planning. The alternative solver check is conditional on the original 588. [Uncached paths](results/uncached.json.xz) · [Transitions](results/transitions.csv) · [Tie tests](results/swap_ties.csv).

## All primary development menus

Enumerate lexicographically and count each undirected adjacent exchange once. Score the improvement retained after possible rejection. “Material” follows Step 2's more-than-one-step convention. Twenty steps is a post-discovery descriptive screen. A pair here means one unordered pair of IDs in one group in one state. Effects are conditional on a neighborhood, with extensive repetition of the same robots.

| Quantity | Four robots | Eight robots |
|---|---:|---:|
| Groups | 871 | 911 |
| Total orders | 20,904 | 36,731,520 |
| Every order same score | 680 | 475 |
| Every order scored zero | 547 | 365 |
| Strict majority at one gain | 741 | 697 |
| At least 90% at one gain | 681 | 538 |
| Pair contexts | 5,226 | 25,508 |
| Pairs changing gain at least once | 332 | 2,188 |
| Pairs affecting gain by ≥2 at least once | 268 | 1,830 |
| Pairs affecting gain by ≥20 at least once | 61 | 282 |
| Pairs favoring both directions somewhere | 5 | 367 |
| All adjacent edges | 31,356 | 128,560,320 |
| ≥1 / ≥2 steps | 1,327 / 1,101 | 3,465,190 / 2,742,211 |
| ≥5 / ≥10 steps | 661 / 419 | 1,599,758 / 919,750 |
| ≥20 / ≥50 steps | 263 / 116 | 471,563 / 163,441 |
| ≥20 with both orders complete | 229 | 347,796 |
| Groups with any ≥20 | 42 | 105 |

Across varying groups the median share of total absolute edge change due to the single most influential pair is 98.1% at four and 47.1% at eight. At eight, 88 of 436 varying groups put all change on one pair. The existence of 367 sign-changing pairs contradicts an unconditional rule giving each pair one preferred direction. [Group and pair summaries](results/landscapes.csv) · [Per-state ledgers](results/detail/).

To test sparse precedence explanations, intersect all positive orders, remove transitively implied edges and count all orders obeying the remaining relations. If even this strongest possible conjunction admits a negative order, no weaker conjunction can fit exactly. Exclude constant labels. At four, at most three edges explain **127/149** variable positive sets exactly. At eight, **136/356** qualify and 164/356 admit a conjunction of any size. For attaining the maximum gain, the corresponding short descriptions cover 175/191 and 218/436. These are in-sample descriptions with no penalty for finding the rules after inspecting every label.

## Local conflict versus early prediction

For each exchange, compare the two first-planned routes from the two orders against their common prefix. Class a crossing of the other's final goal at or after settlement as a target event, even if an earlier transit conflict also occurs. Unavailable routes are kept separate.

| Eight-robot category | All edges | Score changes | ≥20 | ≥20, both complete |
|---|---:|---:|---:|---:|
| Prefix or solo plan unavailable | 6,385,934 | 0 | 0 | 0 |
| Compatible routes | 107,581,069 | 0 | 0 | 0 |
| Transit conflict only | 10,540,537 | 1,854,029 | 84,020 | 34,275 |
| Target crossing | 4,052,780 | 1,611,161 | 387,543 | 313,521 |

Target crossings account for 82.2% of large losses at eight and 245/263 at four. The event is neither necessary nor sufficient. Of large transit effects, 3,729 have two completed plans and no net cost change in the swapped pair. Other robots account for the loss. There are also 548,580 edges at eight with both plans complete and raw cost differing by ≥20 but both rejected. [Event ledger](results/events.csv).

**Before any replanning**, static distance, delay and incumbent overlap offer weak direction evidence. Among changed size-eight edges with a nonempty prefix, favoring the shorter solo static distance gets 1,516,678/2,898,596 right when unequal. Higher incumbent delay gets 1,154,584/2,840,238. A proxy that detects where an incumbent visits the other's goal at or beyond its free-grid arrival and favors that owner gets 609,650/1,100,231. These tests use different subsets. Overlap alone covers 15,113 pair contexts and 274 of 281 with a large later effect. It is common and nonspecific.

**After a two-robot diagnostic**, but before considering other members of the group, calculate the solo crossing lag and added cost of routing around the owner. Predict the owner first if the bypass costs less than the lag. Predict the traveler first if the owner's route blocks it completely. Abstain otherwise. No rule is fit. This is an explanatory test using partial replanning, unavailable for free at selection.

Evaluate only exchanges with at least one earlier robot. This removes the empty-prefix cases that supplied the prediction. Even then, many earlier routes are irrelevant so this is a within-group stability test. It cannot measure out-of-sample generalization.

| Eight-robot test | Evidence |
|---|---|
| Pair coverage | 744/25,508 contexts. Of these, 563 have at least one score change. |
| Equal vote per active pair | 531/563 agree by majority. Three have equal votes. Always favoring the owner gives 434/563 on the same cases. |
| Changed edges | 1,071,574/1,117,981 correct among those predicted. There are 2,931,514 changed edges in all. |
| Large edges | 310,922/315,259 correct among those predicted. The prediction covers 315,259/398,069 large edges but only 138/281 pairs ever producing one. |
| Cheap bypass | 256,016/260,353 large changes favor the owner. Seven pair contexts have at least one large exception. |
| No bypass | All 54,906 large changes favor the traveler. None finish both ways. All 97 active pair contexts favor that direction. |

At four the test covers 276/5,226 pairs and agrees with 143/149 active majority directions. [Information controls](results/prior_controls.csv) · [Coverage and exceptions by layout](results/conditional.csv) · [All signaled pairs](results/direction_cases.csv). The asymmetry has an important selection effect. Blocking one direction prevents it from winning unless the prefix itself removes the block. Conditional accuracy after filtering for changed outcomes should never be sold as a success probability.

## Settings and competing explanations

On the six layouts the numbers of active size-eight pairs with correct majority direction are city 38/38, empty 72/74, maze 206/222, random 77/79, room 94/104 and warehouse 44/46. Excluding maze and room gives 231/237. The city and warehouse layouts supply many repeated large edges. Results are more concentrated by pair than an edge percentage suggests.

Reversing neighbors at four preserves only 237/332 influential pairs and 39/61 large pairs. It introduces 82 newly influential pairs. Seven of 232 pairs with a strict majority in both settings reverse their majority. The separate EECBS and TACKLE snapshots include all 107 and 103 four-robot groups. Only two groups in each have a large exchange. [Tie comparison](results/tie_comparison.csv).

At eight there are 78 groups with large effects early versus 27 late. City has just under 1% occupancy and many large changes. Empty has 34% occupancy and six groups with large changes. Geometry, path length, temporal congestion, incumbent delay, menu composition and stage move together. Eight-robot groups also have many more contexts per pair. [Layout covariates](results/contexts.csv) permit inspection, without attributing these effects to density or size. [Adverse examples](COUNTEREXAMPLES.md) show why the local account needs further testing.
