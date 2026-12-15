# Why one reserved tick can cost 60 steps

**Robot 37 reaches its goal on time. The change is when it can stay there.** A shortest path chosen for 56 will cross the goal much later. If 56 chooses first, 37 has to clear the cell. If 37 chooses first, 56 can use the parallel row. These are simulated ticks, with no conversion to wall time.

![Actual maze cells and goal occupancy in two verified repairs](figures/trajectory.png)

[Open the synchronized replay](figures/replay.html) locally in a browser. GitHub displays HTML source by default. Use ticks 48, 49, 81, 106, 107 and 108. The full-grid view shows all robots. The traces come from the first row of [the matched-pair ledger](results/critical_swaps.csv).

## What physically changes

Put **26, 5, 37, 56, 25, 45, 50, 58** in that planning order. Then exchange only 37 and 56. All robots start moving at tick zero regardless of planning priority. The other 52 trajectories and all endpoints are identical.

| Robot | 37 first | 56 first | Mechanism |
|---|---:|---:|---|
| 37 | 48 | 108 | Reaches (27, 26) at 48 in both. In the second plan moves to (27, 25) at 49, waits there through 107, returns at 108. |
| 56 | 124 | 122 | At 106 is at (26, 26) either way. At 107 can move up to row 25 or right through the goal. |
| 25 | 115 | 113 | Replans after both. Its first path difference is at tick 81. It saves two waits when 56 goes straight. |
| Other five together | 378 | 378 | Same individual costs. |
| Total cost | 665 | 721 | Both are feasible. The incumbent group cost is 727. |
| Fleet gain | 62 | 6 | The 60-step loss is offset by two savings of two. |

Coordinates are zero-based (column, row), with rows increasing downward. Cell 859 is a crossing in a two-row passage. It is **bypassable**. Counting only distance or only first arrival misses the loss. The 60 extra ticks comprise two additional moves and 58 extra waits. A reservation at a future time can change an earlier move because the planner sees a complete route. No robot is surprised during physical execution.

## Is that reservation necessary and sufficient?

The independent [time-layer reachability calculation](src/reach.py) changes only specified reservations, keeping the prefix and all outside paths. The 588 nonzero matched contrasts collapse to 18 distinct combinations of prior route references and focal routes used by this test. They are repeated contexts in one state.

| Intervention | Independent minimum in all 588 contrasts | What it rules out |
|---|---|---|
| Plan 56 against the common prefix | 122 | Establishes the baseline distance. |
| Forbid only cell 859 at tick 107 to 56 | 123 | **Every** 122-step route uses that cell then. A different equally short route cannot rescue this fixed prefix. |
| Reserve that cell for 37 continuously from its early settlement | 124 | An extra two ticks suffice. Parking alone produces the observed cost of 56. |
| Add only occupation of cell 859 at 107 to 37’s original problem | 108 | One vertex-time constraint suffices to force the late settlement. |
| Remove only that occupation from 56’s reservations with the remaining route and edge exclusions still present | 47 or 48, matching the original early cost | Necessary for the observed delay given those other restrictions. |
| Ask for first touch on the late plan | 47 or 48 | The loss comes after first arrival. |

These are single-agent constraint tests. Relaxing a reservation can create an illegal joint plan. Only the two fully checked schedules count toward fleet quality. A different tie convention earlier in the priority list can change the prefix itself. That does not contradict a forced crossing conditional on a fixed prefix.

## Why three other pairs prefer the reverse ordering

Against the frozen complement only, insert a permanent block on the goal from a specified tick onward. Search for the earliest block time permitting any route for the traveler. Monotonicity holds because delaying the block only removes constraints. Separately reserve the owner's entire solo route or just its approach through first settlement. [Raw tests](results/gates.csv) use empty fields for unreachable.

| Traveler | Goal owner | Cell | Owner’s solo arrival | Earliest permissible permanent block | Traveler, solo → with parked owner |
|---|---|---|---:|---:|---|
| 26 | 5 | (31, 22) | 33 | 56 | 56 → unreachable |
| 56 | 25 | (31, 27) | 86 | 113 | 122 → unreachable |
| 45 | 58 | (17, 31) | 66 | 102 | 121 → unreachable |
| 56 | 37 | (27, 26) | 47 | 0 | 122 → 124 |

In each case deleting the post-arrival hold while preserving the approach restores the solo cost. The first three owners can close their targets too early for the traveler to get through. The fourth target can be occupied throughout if the traveler pays two steps. These are space-time reachability properties of this complement. A static map alone does not determine them.

I checked the first stuck robot on all 35,280 incomplete orders. An already parked member of the three named pairs blocks the traveler's route even in isolation in 28,376. The simple single-block explanation leaves 6,904 unaccounted for. For example, 25 itself is first stuck in 2,880 orders. [Failure counts](results/blockers.csv) separate the empirical precedence identity from a causal explanation of each failure.

## A local statement that survives scrutiny

Under a fixed common prefix, consider two feasible solo shortest routes. One robot can settle at time A. The other's chosen route visits that goal for the last time at T ≥ A. If the traveler goes first, settlement costs at least T + 1. If the owner goes first, measure the extra travel cost D imposed on the traveler.

When both pair orders finish and **D is below T + 1 − A**, putting the owner first strictly improves the pair cost by at least the difference. This follows directly from permanent occupancy and shortest-path optimality. If the owner instead closes the only viable passage, that ordering cannot complete. If the two routes are compatible and the planner retains compatible paths, their exchange leaves the same reservations for later robots.

The useful question is how often the signs predicted from the empty prefix persist when earlier and later robots intervene. [The wider test](ADJACENT_SWAP_ANALYSIS.md) excludes empty prefixes from evaluation. [A warehouse counterexample](COUNTEREXAMPLES.md) shows a strict local advantage can reverse at fleet level. [Target symmetry is established work](NOVELTY_CHALLENGE.md). The conditional evidence here does not establish a new general law.
