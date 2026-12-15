# Development audit plan and timing

Base is `eb17409f94e7c8d76b66ed847f668fd98595ccf4`, the Step 2 research branch tip. The requested attachment and verification script have not been available. This is my working identification of the base. All paths in this directory refer to that commit or new development replays. Exclude every validation and evaluation partition and all PCB material.

## Discovery, 2026-12-15 UTC

The archive, including Step 2's reports, is known. Group 3 and 12 of maze1-early and groups 5 and 6 of maze2-early are selected examples. I examined order frequencies, universal precedence conditions, adjacent differences and specific paths on the two 8-agent examples. I replayed both enumerations and maze2-early at four without incumbent pruning with eight fixed grid direction orders. On the canonical group 12, the three precedence requirements classify completion, 504 completed orders worsen the objective and 37 settles late when 56 crosses its goal. Any conditions inferred from those data are descriptive. This record precedes analysis of the following wider replay.

## Attempt to break the explanation

- Take the complete primary Step 2 development menus, six layouts, four cases each, early and late snapshots. Include zeros. Count unique undirected adjacent swaps, conditional on the same ordered prefix and suffix. Distinguish changes in completion, raw costs and clipped gain. Use 20 sum-of-cost steps as a descriptive large-change threshold chosen after discovery. Show sensitivity at 1, 5, 10 and 50. These are not business thresholds.
- Before adding either of a swapped pair, plan each against the common prefix independently. Test whether these two paths conflict, and whether either crosses the other's goal at or after the other's final arrival. The latter event includes simultaneous arrival. Contrast with ordinary transit conflicts and compatible paths. Retain unplannable prefixes and pairs. Compare direction, losses and rescue in both orientations. Use the same classifier from the empty prefix as a weaker prediction available before a complete order.
- A prior crossing of a later robot's goal imposes a minimum final arrival. With no safe route after a parked goal, planning the goal owner first may instead make the other robot impossible to place. Expect opposite preferences in these regimes. Test with exact single-robot reachability and changes to target occupancy, controlling other reservations. Examine equal-length changes and downstream costs even when the pair saves nothing.
- Keep fixed the same cases and groups to check whether direction ever reverses for the same IDs. Test changes of neighbor order separately. Recompute the effect of restarts, changing only the PP low-level convention and holding target PBS fixed. Distinguish pair-only evidence from all-menu results.
- Use layout-level summaries. All historical cases are development data. The cross-check is exploratory. There is no fresh independent test set here.
