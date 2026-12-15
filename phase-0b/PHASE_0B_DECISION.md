# Phase 0B decision · TERMINATE

**Close the proposed movement-policy experiment for this action space and verifier.** The primary sweep found no additional repairable task and no shorter accepted move than minimum displacement. One more board can pass in another execution context, using exactly the proposal every conventional method already chose.

This supersedes the [provisional Phase 0 decision](../RESEARCH_DECISION.md) for the single-footprint pilot. The decision is specific to the existing tasks, fixed routing, permitted translations, rewards and verifier. It leaves broader PCB repair problems open.

## What the independent review changed

The original comparison had few distinct proposals. On [12 unwaived tasks](data/totals.json), only the power bank and carrier had different nonzero vectors across methods. The earlier tie could not distinguish a shared search blind spot from an inadequate action space. Phase 0B enumerated the entire lattice. The [per-task results](EXHAUSTIVE_RESULTS.csv) and [rejection arguments](NEGATIVE_WITNESSES.md) now separate the two explanations.

| Unwaived outcome | Tasks | Evidence |
|---|---:|---|
| No in-bounds translation separates the target | 3 | Doorman, laptop keyboard and PiUPS |
| All pair-clearing sites lose a required contact | 2 | OtterCast and the murex carrier |
| Every remaining site introduces a mandatory copper conflict | 2 | protoesp and laptop power |
| A pass depends on repeated marker attribution | 1 | moco-sc1 |
| Repeatable primary repairs | 4 | AutoPilotPi, EnvOpenPico, the power bank and Fluxpad |

**The strongest evidence against continuing is zero observed search headroom.** The primary feasible set contains [311 independently repeated unwaived moves](data/regions.csv), all on the same four boards solved by the conventional methods. Every set has one connected region and one shortest site. Minimum L2 reaches each of those sites, totaling [0.275 mm](data/methods.csv). The extra 0.025 mm taken on the power bank by other methods is already avoided by that simple baseline. More successful coordinates on a solved board do not establish a new task-level gain.

[The sensitivity run](data/sc1_summary.json) gives a more permissive reading of the ceiling. Fifteen moco-sc1 moves passed both the second comparison and a third check, including the shared conventional proposal at (0, −0.450) mm. Counting this board gives five unwaived tasks with a witnessed pass, still zero additional tasks for an oracle over the conventional proposals. Requiring agreement across the original and subsequent runs leaves four. No primary success depends on the two waiver-matched cases.

## Why a better reward does not rescue this pilot

A count-only reward accepts edits that preserve the target or change contacts. The [reward audit](REWARD_DISAGREEMENT.md) also shows a stricter problem. With byte-identical refilled input files, KiCad sometimes reports the same warning against different item IDs. The existing gate can therefore manufacture or erase connected regions of accepted moves. Training on such outcomes could misidentify report variability as policy improvement. A gate pass also cannot establish that an engineer intended a change.

## Strongest reasons to question termination

The pilots are a small, deterministic sample. Of [147 unwaived eligible markers](data/diversity.json), 53 have some pair-clearing translation. Other movers or objectives might reveal useful failures. One family supplies 80 markers, and the 12 pilots span only nine functional target patterns. Their results cannot establish universal saturation. The power bank also has points farther from a failing neighbor than the shortest edit. The campaign provides no engineering basis for paying extra displacement for that margin.

Full DRC was run on [1,568 nonzero sites](FEASIBILITY_CEILING.md), including every site that survived the necessary tests. The other positions have specific negative witnesses or a hard outline rejection. Untested reward values and target-independent feasibility remain bounded. The ceiling is conditional on those proofs and the recorded gate behavior. [Dropping the two project-specific copper arguments](data/sensitivity.csv) would leave up to six primary tasks possible. A reproducible counterexample to a necessary test would require reopening the affected cells.

These limitations warrant caution in interpretation. They supply no observed advantage for learned search, algorithm evolution or recursive improvement. A different study would first need repeatable measurements, evidence of engineering intent and distinct development cases where a conventional comparator actually misses a verified solution. No training, evolution or held-out board access occurred in Phase 0B.
