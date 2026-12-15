# Frozen verifier for the local movement pilot

## Decision being checked

Accept a translation only when it removes a specified original error, reduces the whole-board error count and preserves every protected invariant below. Passing is evidence of a local geometric improvement in KiCad. It does not constitute fabrication approval, schematic equivalence, or evidence that the engineer wanted the move.

The [frozen manifest](evidence/freeze.json) has SHA-256 `d48bb091dfaaae2b80c3bad99904eaa25e23aac08571974d6058b62be876bf98`. It covers the separate [judge](scripts/judge.py), [KiCad adapter](scripts/native.py), [launcher](scripts/k9), common I/O, selection code, actual tasks, original markers, geometry, component hashes, KiCad binaries and dependency lists. The [search implementation](scripts/search.py) is outside the judge. The evaluation run created the lock before generating proposals. The judge verifies the lock and runs with Python assertions enabled. The lock makes this run inspectable. It is a local integrity check, with no external timestamp or tamper-proof isolation.

## Inputs and scope

1. [Partition](evidence/split.csv) and [eligible objects](evidence/eligible.csv) define the development population. Only audit families can enter. Each original error-level courtyard pair can supply a directed task for either side. Eligible movers have a numeric R, C, L or D reference, two unlocked net-bearing SMD pads, no parent group, an unlocked footprint, a usable courtyard on the occupied side only and a valid KiCad board polygon. The other part has a courtyard on that side. Both item UUIDs must resolve. These are conservative mechanical proxies.
2. Take the lowest SHA-256 of the concatenated board ID, mover UUID and neighbor UUID per board. This deterministic choice ignores search outcomes. The [task list](evidence/tasks.csv) records the original report index and both IDs. An existing waiver is a separate reason to withhold engineering credit. The raw geometric trial includes those cases so the distinction can be audited.
3. A proposal is two integers in the closed interval from −20 to 20. One step is 0.025 mm per axis. The maximum is 0.5 mm per axis. Zero is abstention and the reference. The optimizer cannot supply a board, a rule file, a verifier parameter, a replacement item or a score.
4. Evaluate one proposal per method and seed per board, with a shared cache for identical translations. Independent trials start from the supplied routed board. There is no compounding of accepted edits and no feedback from the gate to the proposal stage.

## Hard checks

**Reconstruct the input.** Rehash the PCB, project and optional custom rule file against [provenance](evidence/provenance.csv). Look up the chosen footprint by UUID or legacy timestamp and confirm its original position. Modify only the two decimal coordinate tokens of its placement. The checker rejects a missing identity or unexpected parse. The accepted input therefore preserves the board contour, copper tracks, vias, net declarations, parts, fixed items, layer assignments, rotations, mask and stackup, rule areas and all other text. A footprint's local pads and graphics move with it. Nothing is rerouted.

**Contain the moved assembly.** Use KiCad's board polygon with holes and the union of the translated courtyard and outside-approximated pad polygons. Require coverage by the board polygon inset by 0.01 mm as a numerical guard. The original project edge rules still apply. The inset is an extra conservative filter. Existing unrelated problems elsewhere on the board are left in place.

**Normalize symmetrically.** In isolated copies with the matching project stem, use KiCad 9.0.8 to load, build connectivity, refill zones, extract an inventory and connectivity graph, and save with settings writes skipped. Restore and hash-check the project and custom rules again. Apply identical processing to the unchanged reference. Compare the refilled candidate with this reference to separate movement from serialization and fill changes. A marker must also occur on the as-shipped original. The manifest replay itself uses the as-shipped board without this normalization.

**Protect connections.** Require equal inventories by UUID after accounting for the declared footprint translation. Fields include reference, part name and value, layer, lock, position, pad parent and number, net name and code, track or via identity, endpoints and width. Require exact equality of each pad's KiCad connected track/via and pad UUID lists. Check for zero reported unconnected items on both versions. The unchanged input plus a graph comparison guards against removing a part, reassigning a pad or changing a contact while leaving total open count unchanged. Connectivity through regenerated copper is checked by KiCad. Field behavior and complete zone equivalence remain outside the graph check.

**Check the complete board.** The judge invokes the local KiCad binary in a fresh configuration directory.

```sh
scripts/k9 pcb drc --format json --units mm --severity-all --all-track-errors -o drc.json board.kicad_pcb
```

An invalid version or unreadable report fails the run. Count error and warning records by the JSON severity field. A multiset key consists of severity, rule type, sorted item UUIDs and full description, including any reported numeric margin. No new key or extra occurrence is permitted. Require the target pair to be absent and the error count to fall strictly. Using descriptions can reject a changed residual margin even if it improves. Changes invisible in those keys can escape detection. KiCad can cap reports. A disappearance alone is insufficient.

KiCad can mark an entry as excluded while retaining its severity field. The frozen full-report gate conservatively counts these too. The [check inventory](evidence/gate_audit.csv) separates them. In this run they occur only on PiUPS's unchanged reference. No winning move depends on their inclusion. The [waiver audit](evidence/matching_exclusions.csv) independently compares the project's stored rule and item identifiers with original active errors. It does not equate a matching pair with the same physical marker location.

## Conventional comparators

All implementation details are in [search.py](scripts/search.py). The shared surrogate projects courtyards to axis-aligned bounding boxes. The placement lattice has 41 × 41 sites. Original same-net straight-track ends lying in a moved pad supply optional attachment anchors. These proxies can miss clearances, curved conductors, concavities, small contact changes, obstacles and electrical intent. Only [judge.py](scripts/judge.py) determines the outcome.

| Method | Proposal rule |
|---|---|
| Identity | Leave placement unchanged, including when no feasible site is found. |
| Minimum displacement | Enumerate the grid and choose the shortest Euclidean translation separating the targeted pair of boxes. Resolve ties by x then y. |
| Greedy local search | Start at zero and take strictly decreasing steps in the eight-neighbor grid until none improves the surrogate. |
| Simulated annealing | Same objective. Run 600 proposals separately for seeds 17, 42 and 91. Use a uniform grid proposal with probability 0.12, otherwise a local proposal including the current cell. Geometrically cool from 4 to 0.004 and retain the best visited state. |
| Mathematical optimization | HiGHS via SciPy MILP. Minimize Manhattan displacement with small deterministic coordinate tie-breaks. Binary side choices separate every nearby courtyard box. Require retained anchors inside their translated pad boxes. Optimality is restricted to this box model. |
| Tetris row legalization | Adapt the classic nearest-free-site row scan to one movable footprint, blocking occupied boxes and filtering by board containment. See the [Tetris description](https://coherent17.github.io/KTPlace/legalization/abacus/01-legalization-and-tetris/). This is a bounded adaptation of a placement legalizer. |
| KiCad zone filler | A separate [native control](evidence/refill.csv) regenerates copper with no placement change on selected zone-related cases. Its diagnostic endpoint differs from the placement trial. |

The greedy and annealing objective is the sum of 8 times a remaining target overlap indicator, 3 times the number of overlapping boxes, 15 times lost anchors, 20 times the total overlap area plus target overlap area divided by the mover box area (floored at 0.01 mm²), and Euclidean displacement in mm. Search computes vectorized grid costs in advance. The states column reports sites examined by each selection rule. MILP leaves that field empty. The protocol matches submissions to the verifier. Compute time varies by method. The grid, scope, energy weights, seeds and one-case sampling rule are pilot choices.

## Audit and limits

- [Baseline results](BASELINE_RESULTS.csv) retain failed trials, seeds and abstentions. Each row links to a verdict. [Distinct checks](evidence/unique_checks.csv) avoid counting reused candidates multiple times. The method field shows one requester of each cached translation.
- [Replication](evidence/confirmation.csv) reruns all accepted raw edits and fresh references. Candidate boards, contact graphs and DRC inputs remain under `work/check` and `work/replication/check`. Review all checks and reports in [evidence/checks](evidence/checks/) and [evidence/replication/checks](evidence/replication/checks/).
- A concrete rejection is [moco-sc1](evidence/checks/ziteh__moco__moco-sc1/0_-18/verdict.json). Total errors fell from 28 to 27 and warning count stayed at 223. A new F.Cu connection-width warning of 0.0473 mm against 0.2000 mm failed the multiset check.
- The corpus does not supply a complete authoritative schematic, fixture, enclosure, library environment or intended exceptions for every board. There is no LVS claim, no blanket signal-integrity or assembly guarantee, and no inference of human authorization to implement a change. KiCad is independent of the proposer, yet remains the shared geometry engine and final checker. Untouched final families receive no proposals.
