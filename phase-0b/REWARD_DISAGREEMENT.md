# Phase 0B · Reward disagreement

**The target-only rule credited 853 unwaived moves that the full gate rejected. Even the full gate changed its decision on an identical R27 edit.** The first finding concerns missing constraints. The second concerns measurement repeatability. Both affect what a search algorithm could appear to improve.

[Pairwise counts](data/agreement.csv) · [Joint outcomes](data/reward_patterns.csv) · [Examples](data/examples.json) · [Control changes](data/control_changes.csv) · [Reproduction](REPRODUCTION.md)

## What each reward observes

All deltas compare to the symmetrically refilled, unedited project. Count KiCad severity fields with exclusions handled as in the [original verifier](../VERIFIER_SPEC.md). All task targets were present on both the shipped board and the primary reference.

| Criterion | Test | Unwaived yes / 1,313 | Matched yes / 255 |
|---|---|---:|---:|
| A | Target error absent for that UUID pair | 1,164 | 247 |
| B | Total error count strictly lower | 467 | 122 |
| C | B plus identical direct pad contacts and zero reported opens before and after | 464 | 120 |
| D | Frozen gate, including inventory, A, C and multiset containment for errors and warnings | 311 | 80 |
| E | D with no matching original project rule and item waiver | 311 | 0 |

The [primary denominators](data/totals.json) are unique nonzero sites with complete DRC reports. The origin, early boundary failures, witness-only points, duplicate proposals and reruns do not enter. These sites include all survivors and deliberately selected diagnostic failures. **These frequencies cannot estimate unconditional reward reliability.** B and C were not measured at every site. The [bounds](data/reward_bounds.csv) allow unknown responses where the necessary tests do not settle them. For A, use the [native pair column](EXHAUSTIVE_RESULTS.csv) for complete geometric information and the report column for actually observed removals. The conservative bounds on unobserved JSON outcomes do not substitute the geometric indicator.

## Pairwise disagreements

Each entry counts exclusive-or decisions on the same checked positions. Rows separate the direction of disagreement. The [full table](data/agreement.csv) also gives intersections, double negatives and the number of affected boards.

| Pair | Unwaived, first only | Unwaived, second only | Matched, first only | Matched, second only |
|---|---:|---:|---:|---:|
| A / B | 702 | 5 | 125 | 0 |
| A / C | 703 | 3 | 127 | 0 |
| A / D | 853 | 0 | 167 | 0 |
| A / E | 853 | 0 | 247 | 0 |
| B / C | 3 | 0 | 2 | 0 |
| B / D | 156 | 0 | 42 | 0 |
| B / E | 156 | 0 | 122 | 0 |
| C / D | 153 | 0 | 40 | 0 |
| C / E | 153 | 0 | 120 | 0 |
| D / E | 0 | 0 | 80 | 0 |

On the unwaived pilots, at least one observed move receives A on nine boards, B on seven, C on seven and D or E on four. Restricting to all 1,128 unwaived survivors of the necessary tests, every move clears the target, 461 receive C and 311 receive D. The 150 excess C successes are concentrated on just two boards. Restricting instead to the 14 distinct nonzero unwaived conventional proposals gives eight A, six C and five D successes, with two D successes on the same board. These subsets have different selection mechanisms. Counts of cells are not counts of independent projects.

## Counterexamples

Coordinates below are integer steps. Each step is 0.025 mm. Codes give A through E in order. [The evidence file](data/examples.json) records the exact before and after counts, altered contacts, removed keys, added keys and report digests. The [report reader](code/audit_archive.py) retrieves the complete original JSON.

| Pilot and step | Primary code | What went wrong |
|---|---|---|
| 03 · protoesp R2 (0, −3) | 10000 | The target cleared. Two new clearances of 0.1942 and 0.1480 mm against 0.2000 mm took errors from 263 to 264. |
| 01 · AutoPilotPi C46 (−7, 2) | 11000 | Errors fell from 68 to 67. No open was reported, yet one pad's direct contact list changed. |
| 08 · Laptop power R44 (0, −1) | 01100 | Errors fell from 384 to 383 with stable contacts and no new keys. A different malformed-courtyard key disappeared. The target remained. The count gain vanished on replay. |
| 14 · moco-sc1 R27 (0, −18) | 11100 | Errors fell from 28 to 27. Both boards reported 223 warnings. The identity of a connection-width warning changed. The same edit passed against a different reference. |
| 11 · rp-micro D1 (0, −1) | 11110 | The complete gate passed. The original project stored an exclusion matching that rule and pair, so E withheld credit. |

A saved waiver can be stale or refer to another physical occurrence. An absent waiver conveys no approval. An identical pad graph cannot establish all electrical or mechanical requirements. Neither D nor E verifies human engineering intent.

## The checker can manufacture a disconnected region

We repeated [six selected primary rejections](data/counterchecks.csv) against independently refilled references. On laptop power, the reference fell from 384 to 383 errors while the same candidate stayed at 383. The apparent reduction at (0, −1) disappeared. OtterCast's unchanged reference also differed by one error. The [changed categories](data/control_changes.csv) were malformed courtyard and hole clearance respectively. The two original probe reports and their replays remain in separate archives.

The largest discrepancy was on moco-sc1. The original full gate rejected all 75 sites that survived the necessary tests. A fresh paired check of the conventional R27 move accepted it. We retained that reference, evaluated **every** surviving site against it, and submitted each alternate pass to a third independent comparison. This was a post-hoc diagnostic. The primary table remains fixed.

| moco-sc1 result | Accepted sites | Four-neighbor region sizes | Shortest mm | Archived baseline accepted |
|---|---:|---|---:|---|
| Original 75 survivors | 0 | None | — | No |
| Second reference on the same 75 | 48 | 33 and 15 | 0.450 | Yes |
| Sites passing both second and third checks | 15 | 15 | 0.450 | Yes |

The third comparison used only the 48 second-run passes. The last row is an intersection. [Coordinates and verdicts](data/sc1.csv) and [component counts](data/sc1_summary.json) also show that eight-neighbor adjacency gives the same result. Under the second reference, x = −20 through −10 and x = 0 through 4 pass at y = −20 through −18. All 33 negative-x passes fail the third comparison. The boundary happens to coincide with the length of the signed x coordinate in the verifier's per-position directory name. This is a warning against interpreting that pattern as a physical constraint.

![SC1 repeat sensitivity](figures/14b.png)

All three runs retain the same error reduction for the baseline. The 0.0473 mm F.Cu warning against 0.2000 mm is assigned different UUID pairs among nearby GND objects. The [attribution comparison](data/attribution.csv) identifies connection width as the only changed issue family in these comparisons. The strict gate treats changed item identity as a new key. We kept that rule unchanged.

### Can the report change with the board bytes held fixed?

We separately investigated the single baseline move. The [fixed-count control](data/stability.csv) includes twelve complete fresh reference and candidate runs. All twelve rejected the move. In its other arm, we copied the **same two normalized board files**, restored the rules and reran only the CLI in twelve isolated locations. Nine pairs met the issue comparison and three did not. The input digests match within each role. Both sides of the comparison kept their respective counts. No pad graph was recomputed for these CLI-only controls.

The [path control](data/path_control.csv) then varied a working-directory prefix across ten configurations using those same normalized bytes. Two pairs introduced no new key. Eight introduced one. This establishes that the instability can occur downstream of refill. Board path, report path and isolated configuration path varied together. The experiment cannot isolate an internal cause, establish that string length alone controls the outcome, or estimate a probability of success.

The [391 primary accepted moves](data/replication.csv) behaved differently. Their fresh replays matched the raw edits, graph digests, counts, complete issue multisets and acceptance. This is strong positive repeatability for those moves only. The rejection controls show why repeating only wins would miss unstable negatives. Reward optimization against that instability could reward a change to reported identity with no geometric benefit.
