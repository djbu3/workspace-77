# I01 · Independent scientific audit

**Decision — [INVESTIGATE](STEP3_DECISION.md).** One future crossing explains a 60-step delay. Planning robot 56 first lets it save two steps through robot 37’s goal. Robot 37 still reaches the goal on time, then has to step aside and wait. If the same crossing has no viable bypass, the useful priority can reverse. The effect is physically real under the specified goal convention. Its value for choosing a repair group is much less certain.

[Play the two plans side by side](figures/replay.html) by downloading the HTML and opening it locally. It embeds the entire verified trajectories and has no network dependencies.

![Two verified plans at the critical tick](figures/trajectory.png)

| Question | Audit finding | Evidence |
|---|---|---|
| Do the restart switches survive? | Yes for the original rules. At 42 starts Maze 1 switches even over the entire menu. At 19 in Maze 2 a 0.05318-step source advantage costs 43 under PBS. Other route ties move the first threshold to 68 for the pair and remove the second switch. | [Distributions and exact calculations](REPRODUCTION_RESULTS.md) |
| Are the outcomes trustworthy? | All 1,486 optimality claims and 296 lower-bound checks pass. A zero gain mixes blocked and completed but rejected plans. | [Verifier and controls](VERIFIER_CHALLENGE.md) |
| What causes the large change? | The traveler’s shortest path must occupy cell (27, 26) at tick 107. Permanent goal occupancy couples this one tick to a very early arrival. | [Physical intervention](PRIORITY_ORDER_MECHANISM.md) |
| Does the local explanation travel? | Target crossings occur on 387,543 of 471,563 eight-agent swaps changing gain by ≥20. The pair-level prediction is selective and uses partial replanning. | [Complete swap census](ADJACENT_SWAP_ANALYSIS.md) |
| Can the sign reverse? | Yes. In a warehouse a locally superior pair saves 20 and costs the next affected robot 42. | [Counterexamples](COUNTEREXAMPLES.md) |
| Is solver-specific selection necessary? | Exact best-of-eight PP and PBS share an optimum on 42/48 size-eight menus and a within-one choice on 44/48. | [Minimax choices and uncertainty](TRANSFER_LOSS_ANALYSIS.md) |
| Is there room for a new learner? | The 27.48-step comparison survives at eight. After full-menu conventional PP screening the mean PBS gap is 0.54. The information available to each comparator matters. | [Headroom](HEADROOM_AUDIT.md) |
| Is this new? | Target symmetry, ordering effects, priority search and restart statistics have clear precedents. The empirical question is where pairwise effects survive the rest of the plan. | [Literature challenge](NOVELTY_CHALLENGE.md) |

## Independence and chronology

The base is [djbu3/workspace-77 at eb17409f94e7c8d76b66ed847f668fd98595ccf4](https://github.com/djbu3/workspace-77/tree/eb17409f94e7c8d76b66ed847f668fd98595ccf4) on `research/i01-mapf-step2`. This audit adds only `research/step3` on `research/i01-step3-audit`. The [Step 1](../step1/) and [Step 2](../i01/) records are unchanged.

1. I verified the archive manifest, inspected raw orders and inferred the three necessary precedences plus a disjunction. I found the late crossing by tracking route changes. I recorded [the initial design](DESIGN.md) in `c1cf7dd` before analyzing the wider replay. The description there of a missing brief records the situation at that time.
2. The user confirmed the commit, then supplied the full brief in text, making the external script optional. I did not open or use `verify_i01.py`. I used no Step 2 Python reports or choice routines as calculation dependencies. Step 2 was known in advance. This is a separate reconstruction of evidence, not an independent sample or a blind replication.
3. I replayed every priority order for each of 1,782 primary groups, recomputed individual shortfalls and extended the four-agent census to 210 alternative development groups. I checked fresh time-layer and A* calculations, re-executed the deterministic target and independently checked the proof obligations. The original SIPP implementation is deliberately shared for exact implementation controls and as split advice in the bound checker.
4. I looked for opposite signs and non-effects, checked the literature, and separated local route changes from full-menu and downstream consequences. The two-agent direction diagnostic and thresholds are exploratory. Validation and final outcomes, the 41 PCB boards, training, policy development and Step 4 were excluded.

## Reproduction

Run from `research/step3` in a checkout of this branch. The analysis uses Python 3.11.16, NumPy 1.26.4, pandas 2.3.3 and Matplotlib 3.10.6. Controlled re-execution needs GNU C++17, tested with GCC 15.2, and nlohmann/json 3.11.3. The archived C++ solver is compiled from its frozen source. The build extracts its definitions up to the original CLI entry point. No imported upstream model or GPU is necessary.

**Inputs.** Point `DEV` at the Step 2 scratch folder containing the six development map files and 24 scenario files in [the hash allowlist](../i01/raw/input_sha256.json). The default is `../../work/i01`. If starting with the official [Moving AI benchmark inputs](https://movingai.com/benchmarks/mapf.html), use the `mapf-map.zip` and `mapf-scen-random.zip` input archives. An optional development-only extraction command is below. It opens exactly the allowlisted members, validates hashes and never requires evaluation results.

```bash
export DEV="$(realpath ../../work/i01)"
(cd ../i01 && W="$DEV" python src/common.py)
```

**Execution modes.** Use a Python environment with the three packages above. The source files use assertions, so leave optimization disabled.

```bash
sha256sum --quiet -c SHA256SUMS
bash src/run.sh tables
bash src/run.sh check
bash src/run.sh full
```

Choose one mode. `tables` regenerates numerical tables and figures from the checked-in raw replays. `check` also compiles the programs and repeats the independent reachability, path and isolated PBS checks. `full` regenerates the solver evidence, including all permutations, uncached witness pairs and the bounded proof checks. Everything runs within the original development allowlist. With the Step 2 local toolchain, configure the compiler before either compiled mode.

```bash
export PATH="$DEV/.venv/bin:$PATH"
export SYSROOT="$DEV/deps"
export CXX="$SYSROOT/usr/bin/x86_64-linux-gnu-g++-15"
export LD_LIBRARY_PATH="$SYSROOT/usr/lib/x86_64-linux-gnu"
```

A system compiler with the JSON header on its include path can omit those compiler variables. `SCRATCH` defaults to the ignored `../../work/step3`. The audit host exposed one logical processor. Full runs are substantial, particularly time-expanded proofs on Paris. Reproduction uses serial jobs for predictable memory use. No elapsed time enters a score. A machine that stops early has incomplete checks. Do not reuse stale output as a completed run. [Regression tests](src/tests.py) run at the end, with an optional [Node playback check](src/check_viewer.cjs). The latter exercises the clock and both cameras with a test canvas, without claiming a browser screenshot test.

## Reading the evidence

- [Compressed replays](results/panel/) contain lexicographically indexed priority permutations. For each state, groups follow the original order at four then eight. Reversed ties and extra initializers in this directory cover four only. For row `r`, read `refs[seq[r]]`. Its slot j indexes `paths` for global ID `g[j]`. A negative ID is unassigned. In the uncompressed witness dictionaries and Maze 2 tie files use `refs[r]` directly. Cells are row-major. The original plan defines the fixed complement and the grid width.
- [Per-order critical evidence](results/critical_swaps.csv) links the two orientation ranks `l` and `r` to [the canonical route pool](results/g12-t0.json.xz). Costs and wait changes are 56-first minus 37-first. Empty divergence fields mean identical routes. [The reverse-order replay](results/uncached.json.xz) stores the rank list and separate A* and SIPP route references.
- [State results](results/states.csv) separate original panel estimates from `ex_` columns computed by enumeration. [Shortfalls by restart count](results/menu_curve.csv) report the minimax group, the two costs of that decision and the minimum mean penalty. [Direction cases](results/direction_cases.csv) list the contexts where the isolated probe made a prediction. [Conditional summaries](results/conditional.csv) include the abstentions. Only the signaled categories have a directional prediction. Counts for different control subsets overlap.
- [Detailed breakdowns](results/detail/) identify each group, pair, event class and prediction. [All numerical outputs](results/) are separate from [source](src/). The manifest covers the scripts, prose, tables, archive and figures. Earlier files retain their own checksum manifest.
