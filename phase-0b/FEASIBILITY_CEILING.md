# Phase 0B · What can a single translation repair?

**Minimum displacement reached all four unwaived successes and each unique shortest displacement in the primary run.** Across the other eight pilots, seven have a direct geometric or contact obstruction. The eighth, moco-sc1, changes outcome when the checker is run again. The very same conventional proposal can pass there. Treat the ceiling as conditional on the measurement protocol.

[Decision](PHASE_0B_DECISION.md) · [Per-task CSV](EXHAUSTIVE_RESULTS.csv) · [Heatmaps](MOVEMENT_HEATMAPS.html) · [Every site](data/lattice.csv) · [Method distances](data/nearest.csv) · [Reproduction](REPRODUCTION.md)

## Coverage and interpretation

We kept the [previously selected movers](../evidence/tasks.csv), original project and custom rules, fixed routing, unchanged board boundary, orientation, fixed objects, components, nets and [frozen gate](../VERIFIER_SPEC.md). Movement is a translation of one unlocked two-pad SMD footprint from the original board. For integers x and y in [−20, 20], the offset is (0.025x, 0.025y) mm. Each position is independent. The unchanged origin is a reference. Nothing is learned or chained. Only the 14 development pilots were staged. The 41 held-out board inputs and reports were not opened.

**All 23,534 sites were enumerated. The primary D decision is resolved under the [necessary-condition proofs](NEGATIVE_WITNESSES.md). Whole-board DRC enumeration is incomplete.** Of 23,520 nonzero translations, 287 were rejected by the frozen inset check, 21,665 were tested only through a negative witness, and 1,568 received complete KiCad checks. The latter include all 1,372 survivors and 196 diagnostic moves with witnesses. The [previous cache](../evidence/unique_checks.csv) supplied the 14 unchanged references and 16 of the nonzero checks. No unmeasured point received a success, a guessed error count or a guessed connectivity pass. All primary accepted moves were independently rerun. See the [totals](data/totals.json), [witness checks](data/witness_checks.csv), [raw verdicts](data/checks.jsonl) and [replay comparisons](data/replication.csv).

| Primary stratum | Tasks | Moves | Inside | Pair clear | Survive necessary checks | Full reports on moves | Repeated D passes | Credit after E |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| No matching waiver | 12 | 20,160 | 19,873 | 5,579 | 1,128 | 1,313 | 311 | 311 |
| Matching waiver | 2 | 3,360 | 3,360 | 820 | 244 | 255 | 80 | 0 |

The complete primary gate checks the refilled reference, whole-board error reduction, target identity, inventory, pad contacts, zero opens and absence of any new error or warning key. Each winning edit passed again in a separate configuration with a fresh reference, matching raw edit hashes and counts. The independent process uses the same KiCad implementation. The two [zone-fill interruptions](data/interrupted.jsonl) were retried from clean scratch directories. Both yielded full verdicts. A crashed subprocess supplied no engineering label.

## Per-task ceiling

Inside counts the structurally admissible nonzero moves. **F** asks whether a move preserves inventory and connections with no new issue, even if the original target remains. Its lower bound counts directly observed qualifying moves. Its upper bound also allows every unresolved F position. A persistent target can rule out D without resolving F. The CSV additionally gives bounds using the physical checks alone, before the new-marker constraint.

**Pair** counts admissible positions clearing the exact native courtyard test. **A** is observed target disappearance in a full report. **S** counts sites without a negative witness. **Run** counts full reports, including targeted cross-checks. **D** counts primary complete passes confirmed by replay. **Min** is Euclidean movement from the origin in mm. **Gap** is the smallest Euclidean distance in mm from a nonzero conventional selection to any verified solution. An em dash means there is no such distance in that run. **Regions** counts maximal four-neighbor components of verified sites. Every count is available in [EXHAUSTIVE_RESULTS.csv](EXHAUSTIVE_RESULTS.csv). Board names open rendered PNGs.

| Unwaived board · mover | Inside | F bounds | Pair | A | S | Run | D | Min | Gap | Regions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [AutoPilotPi · C46](figures/01.png) | 1,680 | 116–488 | 779 | 306 | 305 | 315 | 108 | 0.050 | 0 | 1 |
| [Doorman · D1](figures/02.png) | 1,393 | 5–908 | 0 | 0 | 0 | 8 | 0 | — | — | 0 |
| [protoesp · R2](figures/03.png) | 1,680 | 1–264 | 738 | 9 | 0 | 16 | 0 | — | — | 0 |
| [EnvOpenPico · C16](figures/04.png) | 1,680 | 14–701 | 898 | 437 | 436 | 440 | 12 | 0.025 | 0 | 1 |
| [OtterCast · L3](figures/05.png) | 1,680 | 0–481 | 656 | 3 | 0 | 6 | 0 | — | — | 0 |
| [Power bank · C9](figures/06.png) | 1,680 | 177–294 | 868 | 182 | 180 | 229 | 133 | 0.100 | 0 | 1 |
| [Laptop keyboard · D41](figures/07.png) | 1,680 | 3–1,030 | 0 | 0 | 0 | 4 | 0 | — | — | 0 |
| [Laptop power · R44](figures/08.png) | 1,680 | 2–475 | 738 | 10 | 0 | 18 | 0 | — | — | 0 |
| [PiUPS · R5](figures/09.png) | 1,680 | 3–596 | 0 | 0 | 0 | 5 | 0 | — | — | 0 |
| [murex carrier · C23](figures/10.png) | 1,680 | 0–503 | 82 | 3 | 0 | 10 | 0 | — | — | 0 |
| [Fluxpad · C23](figures/12.png) | 1,680 | 102–528 | 697 | 135 | 132 | 180 | 58 | 0.100 | 0 | 1 |
| [moco-sc1 · R27](figures/14.png) † | 1,680 | 0–947 | 123 | 79 | 75 | 82 | 0 | — | — | 0 |

| Waiver-matched board · mover | Inside | F bounds | Pair | A | S | Run | D | Min | Gap | Regions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [rp-micro · D1](figures/11.png) | 1,680 | 81–598 | 820 | 247 | 244 | 251 | 80 | 0.025 | 0 | 1 |
| [moco-rd501 · R27](figures/13.png) | 1,680 | 3–900 | 0 | 0 | 0 | 4 | 0 | — | — | 0 |

† **moco-sc1 has a reference-sensitive outcome.** Its primary zero is an observed result. It cannot establish that no movement can pass on another run. See [alternate map](figures/14b.png), [all repeated survivors](data/sc1.csv) and the [reliability investigation](REWARD_DISAGREEMENT.md). All conventional methods selected (0, −0.450) mm here.

## Why the other boards fail

Within the unwaived group, apply the following rejection reasons in order to avoid counting the same site twice. [totals.json](data/totals.json) provides this partition. The [nonexclusive counts](data/reasons.csv) separately describe actual gate failures and new marker types.

| First failed necessary test | Moves | Interpretation |
|---|---:|---|
| Inset outline | 287 | All are on Doorman. |
| Target still collides | 14,294 | No in-bounds translation separates the pair on Doorman, the laptop keyboard or PiUPS. |
| Lost required direct contact | 2,551 | All 656 pair-clearing OtterCast moves and all 82 carrier moves lose a required edge. |
| A new courtyard pair | 796 | This includes 48 of the 123 pair-clearing moco-sc1 moves. |
| A new clearance or hole conflict | 1,104 | The remaining 720 protoesp and 384 laptop power moves hit these tests. |
| No negative witness | 1,128 | Each received a full check. Of these, 817 failed and 311 passed. |

No bounding-box surrogate eliminates a site. The native tests use the KiCad collision operations on actual contours, original direct-contact shapes, and identified fixed obstacles. No positive verdict follows from passing them. [The proof and implementation](NEGATIVE_WITNESSES.md) identify the assumptions and comparison with full reports. A [sensitivity calculation](data/sensitivity.csv) discards each class of witness while retaining actual failures. Discarding the two specialized copper arguments alone raises the primary upper bound from four to six boards. Discarding all contact, collateral courtyard and copper arguments leaves an upper bound of nine. The direct reports alone do not prove a four-board ceiling.

## Is a better search plausible here?

Only the power bank and carrier have multiple distinct nonzero proposals across methods on unwaived tasks. Every method abstains on the laptop keyboard and PiUPS. [Nearest solutions](data/nearest.csv) include identity, abstentions and individual annealing seeds. A selected valid site has zero nearest-site distance even if its distance from the origin exceeds the minimum. The power bank illustrates this. (0.100, 0.075) mm passes at displacement 0.125 mm. Minimum L2 chose (0.100, 0) mm and reached 0.100 mm. The [method sums](data/methods.csv) on the four successful tasks are 0.275 mm for minimum L2 and 0.300 mm for every other nonidentity comparator. There is no remaining primary improvement in coverage or shortest displacement.

![Power bank geometric and whole-board grids](figures/06.png)

[Region statistics](data/regions.csv) and [each accepted site](data/verified_sites.csv) give additional detail. The primary accepted set on each successful board is connected under both four- and eight-neighbor adjacency. Each has a unique shortest point. EnvOpenPico has just the line x = −1 and y = −6 through +5 in grid steps. Every shortest point lies one step from a nonpass, counting identity as a nonrepair. The power bank contains a point at (8, −1) steps whose nearest nonpass is 0.125 mm away. That is a different possible objective. The lattice supplies no physical tolerance distribution or human authorization to optimize it. Adjacency describes endpoint geometry only. Every edit starts from the original board.

## Generalization beyond the selected movers

The [marker register](data/markers.csv), [directions](data/directions.csv), [family table](data/families.csv), [binary masks](data/masks.csv) and [diversity summary](data/diversity.json) cover all eligible development markers. [Selection](../scripts/tasks.py) was rechecked against the supplied eligibility file for all represented boards. Opposite movable sides of a marker are alternate directions. The native pair masks agree after reversing the movement when both directions exist. Additional markers receive pair geometry analysis only.

| Unit | All | Unwaived | Matched |
|---|---:|---:|---:|
| Directed tasks | 190 | 169 | 21 |
| Distinct board and marker indices | 166 | 147 | 19 |
| Boards | 14 | 12 | 3 |
| Frozen project families | 12 | 11 | 3 |
| Components after linking shared footprint instances within boards | 122 | 118 | 5 |
| Unordered footprint library pairs | 54 | 47 | 8 |
| Exact normalized courtyard pair geometries | 87 | 71 | 16 |
| Different target-collision masks on the lattice | 25 | 24 | 6 |
| Family and mask combinations | 45 | 39 | 7 |
| Markers with no pair-clearing translation | 108 | 94 | 14 |

A board can contain both matched and unwaived markers. Family labels are the [existing leakage partition](../evidence/split.csv). The [normalization](code/families.py) removes common translation, direction, rotations by quarter turns and reflections. Exact signatures use the pair of KiCad contours in nanometres, including holes, independent of starting vertex and winding. A functional signature uses all 1,681 collision bits under the same grid symmetries. It collapses geometries that behave identically for this target and step size. It ignores pad connectivity, adjacent objects and intent. Neither count establishes statistically independent engineering problems.

One family contributes 80 of the 147 unwaived markers. A single Cherry ULP switch and SOD-523 diode library pairing occurs 78 times. The family concentration index 1 / Σ(family share)² is 2.93 for the unwaived pool. It measures concentration, with no independence assumption. Only 53 unwaived markers in 10 families and 23 mask classes can even clear the pair. The 12 unwaived pilots span nine mask classes. The remaining development population may contain search problems the pilots miss. No held-out extrapolation is justified.
