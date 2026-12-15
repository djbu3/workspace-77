# Verifier and certificate audit

**Assessment.** The archived primary panel supports statements about returned feasible improvements. Local optimality is established on a subset. The verifier cannot tell us whether the candidate list contains the best possible intervention, or whether one layout represents other maps.

## Feasibility and accounting

The C++ planners and [Python checker](src/verify.py) are separate implementations. [Problem](src/common.py) parses the original files, translating scenario column and row to row-major IDs. It checks agent count, start, goal, obstacles, legal moves including wait, vertex collisions, opposite traversals, and end-of-path padding. An agent whose path ends is still present. Only the **last** arrival counts. A route that visits its goal, leaves and returns is valid unless it violates another rule. The last step cannot be an artificial extra wait at the goal.

For a full accepted repair, only selected IDs are replaced. The verifier checks the parent hash, route endpoints, every occupied time against the fixed complement and each changed pair, and all future visits to each new terminal. It also checks every available route in a failed prefix. Time and agent dependent checks share a cache only within a single group. Full path cost and group cost difference must agree. Positive native outputs must include a correct route for every requested ID. The independent driver logs rejection when a reported result is incomplete.

- **Retained plan.** On absence of a verified strict improvement the original feasible solution gives zero realized gain. A full valid proposal can have negative raw improvement. The controlled result stores its cost. Native engines sometimes suppress non-improving paths. Their proposal feasibility then remains unknown.
- **Incomplete PP.** `over_incumbent_or_blocked` means no path for the next agent within the remaining admissible cost of this ordered prefix. The code does not distinguish those two causes. It proves nothing about another priority order or another group solution. `low_cap` denotes unresolved search. A missing path has index −1.
- **PBS.** `order_tree_exhausted` describes this priority search only. The one main occurrence was maze scenario 2, later stage, size eight, group 1. Its attainable gain remains in [0, 6]. Search failure is compatible with a feasible parent.
- **Restricted CBS.** `optimal` requires a verified solution and a matching admissible lower cost bound. `cbs_cap` leaves an interval. A low-level limit cannot delete a live branch. The earlier spatiotemporal A* diagnostics also contain `root_incomplete`. All explicit diagnostic failures are retained.

## Why the bounds are valid

1. The parent, or any better collision-free plan found under the same permissions, supplies an upper bound on **cost**. Each incumbent path is individually feasible against the complement, so isolated infeasibility would be an error or an incomplete search.
2. At the root, each freed agent independently minimizes its cost against all fixed reservations. The sum lower-bounds every joint solution. [SIPP](src/sipp.inc) permits waiting within a contiguous safe interval. Arrival earlier in that interval dominates a later arrival since waiting is legal. The goal is accepted only in an interval that extends indefinitely. An edge swap is checked at each candidate departure. Static shortest distances are admissible. The preflight fallback uses static distance for any unresolved root path.
3. A CBS conflict is either shared occupancy or an opposite edge traversal. Any valid solution avoids at least one of the two offending events. The two child constraints therefore cover all valid continuations. Reoptimize the constrained agent. A branch can be discarded if its independent lower bound cannot beat a witnessed plan. The single-agent cost ceiling in this step subtracts the other agents' current lower bounds. This is valid under the node's constraints.
4. When capped, keep the minimum of the incumbent cost and open lower bound. If a low-level run is interrupted during splitting, retain the parent's bound. A proof requires closing the cost gap. For old group cost C and cost interval [L,U], the gain lies in [C−U,C−L]. Taking maxima of both gain endpoints across groups bounds the best menu gain. A solver's verified gain can improve the lower endpoint even if no proof completes.

These are algorithmic certificates based on trusted code and saved bounds. We do not ship a formal proof trace of every CBS node. The following independent checks look for counterexamples.

## Checks performed

| Check | Observed evidence |
|---|---|
| [All primary and initializer panels](raw/verified_sipp.json) | 54 states, 2,004 groups, 224,079 distinct within-group PP order evaluations. 147,804 complete proposals, 76,275 bounded or blocked prefixes. 2,003 completed PBS calls and one exhausted order tree. All 40,156 cached agent-route combinations passed. |
| [Primary subset](tables/groups.csv) | 825/871 exact at four and 661/911 at eight. The remaining 46 and 250 have bounds. Six EECBS states add 222 groups, 175 exact. |
| [After TACKLE](tables/stronger_checks.csv) | 214 additional groups, 172 exact. All 4,622 route checks passed. |
| [Independent time-layer BFS](src/check_root.py) | 101 groups over the first scenario on each layout at three stages or starts. Checks top delay, first uniform and first walk when that exact slot exists. All sums matched the CBS root. In 70 cases a joint witness attained that independent lower bound. [Individual minima](raw/bfs/). |
| [Boolean time-expanded flow](src/certificate.py) | For 12 small four-agent groups, asked whether any valid plan beats the CBS lower cost bound by at least one. Nine OR-Tools CP-SAT infeasibility proofs, three layer-size guards, zero observed contradictions. [Records](raw/proof/). A guard contributes no corroboration. |
| [Earlier A* runs](tables/cap_checks.csv) | Compared 188 unbounded-prefix and 825 bounded-prefix group records against the final implementation. Every pair of attainable intervals overlapped. When an earlier run proved an optimum it remained in the later interval. Returned heuristic gains need not coincide. |
| [Replay tests](src/replay.py) | Recomputed the first uniform group at both sizes for scenario 1 on all six layouts. All 12 matched exactly, including paths, PP order references, PBS, CBS and bounds. Reject tests cover invalid or missing paths, terminal padding, swap, vertex conflict, late goal occupation and the PBS failure sentinel. A leave-and-return fixture is accepted. Unit fixtures do not enter performance results. |
| [Independent releases](tables/foreign.csv) | No positive native witness exceeded the reported attainable upper bound across the 219 checked groups. The independent engine is a feasible lower-bound check, never a proof of optimality. |

The [flow check](raw/proof/) has its own reachability construction. It enforces hard outside vertices and reverse-edge reservations, conservation of unit flow per robot, shared cell and undirected edge capacities, and a monotonically increasing final-arrival indicator. Deadlines subtract other agents' static minimum costs from the requested total. Outside visits after the truncated horizon are tested explicitly. This targets the dangerous failure mode of an overstated lower cost bound.

## A concrete false-positive trap

For one warehouse1-late group, Unified PBS printed `init_replan_cost: 945`, `pbs_replan_cost: -1` and `Improvement: 946`. The executable calculates the displayed difference even when termination sets the cost to −1. [The upstream Python caller](https://github.com/ChristinaTan0704/mapf-lns-unified/blob/d8fab81b25b564fe23c278298ac989f092bbb7d7/utils/exe_funs.py#L56-L99) explicitly catches the sentinel. This observation does **not** implicate the published evaluation. It shows how a new wrapper that trusts a single line could manufacture a large positive label. Our [adapter](src/unified.py) required successful completion and a path witness for gain. [The retry at 20 seconds](raw/challenge/timeout.json.xz) produced a valid solution with group cost 945, for zero gain. Neither the original timeout nor the completed PBS tie proves zero opportunity.
