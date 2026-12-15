# I01 · Learning from repairs when the repair solver changes

[Decision](STEP2_DECISION.md) · [Findings](PRELIMINARY_FINDINGS.md) · [Protocol](EXPERIMENT_PROTOCOL.md) · [Baseline reproduction](BASELINE_REPRODUCTION.md) · [Verifier](VERIFIER_AUDIT.md) · [Failure analysis](FAILURE_ANALYSIS.md) · [Notebook](EXPERIMENT_LOG.md)

**Scope.** Development evidence collected on 16 December 2026 in Seoul. The branch `research/i01-mapf-step2` starts at `68d97a2272c36615e367b3f9a44453bf475174ac`. The [eight Step 1 documents](../step1/STEP1_DECISION.md) are preserved alongside this folder. I01 is the only active direction. There is no new selector, training, self-improvement, PCB work or use of held-out boards.

## Partition contract

The [Moving AI MAPF archives](https://movingai.com/benchmarks/mapf.html) contain inputs. We read only the following maps and random scenarios 1, 2, 3 and 4 on each, taking the first N agents in file order. [Hashes](raw/input_sha256.json) cover the six maps and 24 scenario files. Ignore the last scenario field, which uses a different motion model. Recompute cardinal distances by BFS.

| Development family | Layout | N | Reason for inclusion |
|---|---|---:|---|
| Random | random-32-32-20 | 150 | IJCAI example and Unified setting |
| Empty | empty-32-32 | 350 | Open layout, Unified training density |
| Room | room-32-32-4 | 90 | Repeated doorways |
| Maze | maze-32-32-2 | 60 | Long corridors |
| Warehouse | warehouse-10-20-10-2-1 | 250 | Aisles, established artificial warehouse benchmark |
| City | Paris_1_256 | 450 | Larger urban geometry, Unified training density |

These are six layout clusters. Each is a **single** representative. The four scenarios share geometry and two stages share starts and goals. Neither is a new independent family. Density, length and layout are confounded. The additional low-density and corridor settings are investigator choices. No generated instances enter the performance results.

**Validation reserved.** Berlin_1_256, empty-48-48, random-64-64-20, room-64-64-8, maze-128-128-2 and warehouse-20-40-10-2-1, all scenarios. **Final reserved.** Game layouts den312d, den520d, ost003d, brc202d, ht_chantry, ht_mansion_n, lak303d, lt_gallowstemplar_n, orz900d and w_woundedcoast, all scenarios. All other inputs are unused. No validation or final outcomes were opened, generated or used for selection. The source archive directory and public model packages span additional maps. Only allowlisted input members and two development layouts' weights are used. Treat the final games as related game layouts, not ten independent domains. Reusing any external trained weights in future tests requires a training-overlap audit. No Step 2 code path selects those games. `common.files` rejects unknown cases.

## Reproduction

Start in `research/i01`. Git tracks xz-compressed JSON with full witnesses and plain CSV. Third-party builds, inputs, checkpoints and Python environments go in ignored `../../work/i01`. See [source index](src/) and [table index](tables/). Standard Python 3.11, pandas, NumPy, Matplotlib and the standard library suffice to read and regenerate the descriptive results. The scripts use assertions. Do not disable them.

```bash
sha256sum -c SHA256SUMS
bash src/tables.sh
```

This regenerates the main analysis and graphics without running solvers. The targeted follow-up tables `challenges`, `remeasured` and `stronger*` have their own scripts. The primary analysis reads the saved remeasurement table. For complete local verification use the following on x86-64 Ubuntu 26.04 with Git, curl, uv, patch, dpkg-deb, binutils and the matching system runtime libraries.

```bash
bash src/setup.sh
source src/env.sh
python src/replay.py
python src/verify.py panels cross sipp
```

The [setup](src/setup.sh) pins the five public Git revisions, obtains Unified submodules at their gitlinks, checks the single-header JSON library, and verifies the Ubuntu package digests in [the package list](src/ubuntu.tsv). It builds the original binaries with the [documented I/O and seed edits](src/adapt.py). [Requirements](src/requirements.txt) include CPU PyTorch and OR-Tools. The Orig-SVM and Orig-NNS Dropbox URLs come from the pinned Unified docs. The four [checkpoint digests](src/checkpoints.json) are checked before inference. The published artifacts are third-party downloads, so their continued availability is outside this repository's control. No credentials are needed to read these public inputs under normal conditions.

```bash
bash src/rebuild.sh
```

This last command runs development experiments. It defaults to a **separate** `../../work/i01/reproduction` tree. Stages reuse existing result files, so set fresh `I01_RAW`, `I01_TABLES` and `I01_FIGURES` paths together for a new run. The archived panels remain authoritative for exact replay. Native timed runs depend on machine load. The original run used WSL Linux on an Intel i7-7500U, four logical processors, roughly 8 GB RAM, GCC 15.2, Boost 1.90, Eigen 3.4, nlohmann JSON 3.11.3 and Python 3.11.16. C++14 with O2 and NDEBUG builds native releases. C++17 with O3 builds the controlled solvers. No GPU was used.

**Reproduction boundary.** The published anchors use time guards and the original solvers may use additional RNGs. The 15-second guard shortened some native runs. A different machine can freeze a different Paris state and yield different follow-ups. A fresh run generates its own states and conditional audits. Original case-specific probes in `witness.py`, `challenges.py` and `follow.py` describe this exploratory investigation. They do not create a confirmatory split. For a new population, the archived conclusions and manually written text do not update automatically. I verified local builds, individual stages, full archived reanalysis and exact replay of a sample. I did not rebuild the whole environment from an empty second machine.

## Data dictionary

| Location | Contents and linkage |
|---|---|
| [native](raw/native/) and [extended](raw/extended/) | Configurations, seeds, solver output, native traces and validated final paths. Keys such as `maze1-early` denote family, scenario and stage. Timed reruns are separate. |
| [menus](raw/menus/) | Original cost, distance vector, SHA-256 of the ordered path list, unedited generator logs, groups and every generator of each eligible group. Group IDs are zero-based within state and size. |
| [sipp](raw/sipp/) | Main controlled panel and six EECBS alternatives. Groups are in menu order, size four first. `old` is group cost. `paths` is a local dictionary of routes. Each attempt's `ref` indexes those routes in sorted agent order, with −1 for an unplanned agent. Cells use row × width + column. |
| [panels](raw/panels/) and [cross](raw/cross/) | Initial and bounded space-time A* diagnostics. These retain cap failures and are excluded from main estimates. [Coverage check](tables/cap_checks.csv). |
| [unified](raw/unified/), [challenge](raw/challenge/), [learned](raw/learned/) | Independent solver releases, post-hoc PBS probes, and released-checkpoint inference including scores, proposals, rejected attempts and positive path logs. |
| [follow](raw/follow/) and [replicas](raw/replicas/) | Decision pairs, continuation seeds, all orders, outcomes, accepted path changes and cost histories. Identical initial paths imply zero paired effect and share the continuation. |
| [bfs](raw/bfs/) and [proof](raw/proof/) | Independent single-agent bounds and joint Boolean-flow checks. |
| [witness](raw/witness/) and [remeasured](raw/remeasured/) | Exhaustive orders for two preselected groups and extra independent draws for selected pairs. |
| [stronger](raw/stronger/) | Separate post-hoc states, menus and repairs after TACKLE. |

A stochastic PP observation is a seed plus an ordered list of eight references into `pp`. `draws.A`, `draws.B` and `draws.E` hold eight such batches each. Repeated orders reuse a deterministic path computation. `priority` identifies the four deterministic orders. `pbs` and `cbs` store planner outcomes. For a failed PP or PBS call, the proposal is incomplete and the retained full plan is feasible. For a complete proposal, `cost` and `gain` describe the returned group and accepted improvement. The full accepted cost is `soc − gain`. CBS records `lb` and `ub` in cost units and `gain_bounds` in reversed improvement units. `exact` is null without a certificate. See [the verifier audit](VERIFIER_AUDIT.md) for status semantics.

## Reading an observation

```python
import json, lzma
with lzma.open("raw/sipp/maze1-early.json.xz", "rt") as f:
    state = json.load(f)
group = [d for d in state["groups"] if len(d["g"]) == 8][12]
batch = group["draws"]["E"]["refs"][0]
gain = max(group["pp"][i]["gain"] for i in batch)
print(state["soc"], group["g"], gain, group["pbs"]["gain"], group["gain_bounds"])
```
