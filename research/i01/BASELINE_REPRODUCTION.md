# What reproduced and where comparisons stop

[Native runs](tables/native.csv) · [Learned decisions](tables/learned.csv) · [Implementation checks](tables/foreign.csv) · [Development protocol](EXPERIMENT_PROTOCOL.md)

All reported measurements below are local development results unless explicitly attributed to authors. This is a partial reproduction. The five public repositories and submodules are pinned in [setup.sh](src/setup.sh). The release preserves the original action each method controls.

## Published designs and executable coverage

| Study and original code | What was checked | Scope here |
|---|---|---|
| [Li et al., IJCAI 2021, Experiments 2–4](https://www.ijcai.org/proceedings/2021/0568.pdf) · [MAPF-LNS](https://github.com/Jiaoyang-Li/MAPF-LNS/tree/95785de66f8fbdb91fed871e1a56c8c563f39b1f) | Delay seed and tabu, random walk, intersection, random groups, adaptive weights. Experiment 2 uses agent-based neighborhoods of four, random-order PP, EECBS with weight 1.1 and restricted CBS. | Built the C++ release and ran all three repairs on one exact published scenario at 60 seconds. Its output flag uses the original spelling `destoryStrategy`. Enabled the existing final-path writer. |
| [Huang et al., AAAI 2022](https://taoanhuang.github.io/files/aaai22.pdf) · [LNS-ML](https://github.com/hta1996/LNS-ML/tree/994e958bb345ac6b6b045c4e5984e8e79e0f394d) | Scores sampled groups by features normalized within a candidate pool. Gain supervision and rank labels depend on the repair policy. The source allows ranked retries. | Read the C++ feature, sampling, prediction and update logic. Used the Unified Orig-SVM release and its inference features. No claim of matching the original training pipeline or the paper's model weights. |
| [Yan & Wu, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/d41f8403e9bb5141bc2c81fad7658185-Paper-Conference.pdf) · [NNS](https://github.com/mit-wu-lab/mapf_neural_neighborhood_search/tree/35968af0aa7a55ba8a7a8901a16b32087c33f435) | Neural candidate scoring, PBS improvement labels, history-dependent filtering and the size and generator choices. | Ran the Unified Orig-NNS checkpoint and original versus Unified first-decision filter semantics. No retraining or full learned trajectories. |
| [Tan et al., unified reevaluation](https://arxiv.org/html/2407.09451v2) · [Unified](https://github.com/ChristinaTan0704/mapf-lns-unified/tree/d8fab81b25b564fe23c278298ac989f092bbb7d7) | Its Table 1 compares PP and PBS with LNS2 starts, 25-agent random walks and 60 seconds. Other settings vary by map and selector. | Built the pinned [generator](https://github.com/ChristinaTan0704/mapf-lns-exe/tree/b16602452ff20e9e161049812dce6d885319e1e4), [PP](https://github.com/ChristinaTan0704/mapf-lns-exe/tree/44dbcf0edd63d9d44eed0ad87520b123ab7c63fe) and [PBS](https://github.com/ChristinaTan0704/PBS-LNS/tree/35404c4b9af2e44e1478db03660dfd99b71e79e9). Replayed fixed groups for implementation sensitivity. This does not reproduce the full time curves. |
| [Phan et al., TACKLE](https://thomyphan.github.io/files/2026-aaai-preprint1.pdf) · [release](https://github.com/thomyphan/counterfactual-mapf-lns/tree/02f091a3d3d4124c81bed2e0c173bba38fa43bf4) | The intervention here is the delay seed, followed by the native group construction and PP. The README demonstration uses Paris with 1,000 agents, 60 seconds and top 32 seeds. | Built the C++ implementation. Ran TACKLE-Roulette with K=32, canonical tabu, greedy highest delay, delay roulette, random groups and adaptive control. The release forces neighborhood size eight in the constructor. Our Paris density is 450. |
| [Ma et al., consistent prioritization](https://ojs.aaai.org/index.php/AAAI/article/view/4758) · [SIPP](https://www.ri.cmu.edu/publications/sipp-safe-interval-path-planning-for-dynamic-environments/) | A priority graph and a single-agent safe-interval search have different roles. | Controlled implementations share the low-level planner. The independent PBS binary uses a different search and tie behavior. |

## Published numerical anchor

The original [IJCAI Table 1](https://www.ijcai.org/proceedings/2021/0568.pdf) reports means across 25 random scenarios per setting. On random-32-32-20 with 150 agents, the initial solver is EECBS. We used random scenario 1 as in Figure 2, and Experiment 2's agent-based settings for the comparison. Every local run started at cost 4,408. The cardinal lower bound was 3,485.

| Repair | Paper mean delay | Local delay | Local cost | Paper iterations, thousands | Local attempts |
|---|---:|---:|---:|---:|---:|
| PP | 383 | 368 | 3,853 | 48 | 41,868 |
| EECBS | 401 | 384 | 3,869 | 20 | 11,657 |
| CBS | 382 | 364 | 3,849 | 10 | 6,908 |

The ordering and similar final costs reproduce qualitatively. All three local delays sit below the paper means. Iteration counts differ substantially, especially for EECBS. One scenario, CPU, compiler and concurrent development jobs differ. The trials used the original timer. We verified the action, initial cost, settings and path sums. We cannot separate hardware from scenario effects on throughput. The published 74% PP advantage concerned area under a curve over many settings. No such proportion is estimated here. These timings are replication diagnostics only.

## Native selection from matched starts

Release PP initialization with InitLNS fallback, 512 subsequent attempts, PP repairs, one seed per scenario. The important control is the full original choice process, including small groups returned by a walk and TACKLE's online updates. These policies visit different states. Lower mean final delay is better.

| Layout | Start | Uniform groups | Greedy seed | Tabu walk | Delay roulette | Adaptive | TACKLE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Paris | 7,869.25 | 6,201.50 | 472.00 | 845.75 | 671.25 | 881.00 | **189.25** |
| Empty | 3,325.00 | 2,761.25 | 2,965.25 | 2,506.75 | 2,585.00 | **2,448.00** | 2,456.25 |
| Maze | 1,107.00 | 695.75 | 773.25 | **581.75** | 597.25 | 643.00 | 629.75 |
| Random | 1,003.25 | 650.75 | 824.75 | **461.50** | 496.50 | 492.50 | 482.75 |
| Room | 984.25 | 652.50 | 811.25 | 616.75 | **601.25** | 632.75 | 628.50 |
| Warehouse | 4,894.75 | 2,798.75 | 2,503.75 | 922.00 | 1,070.75 | 996.25 | **841.75** |

Four scenarios per layout. Six policies × 24 instances reached 512 attempts. Fifteen needed a longer 180-second guard. The [initial records](raw/native/) and [extensions](raw/extended/) are distinct. All compared starting costs match within case. The solver starts each policy from the same seed and initialization path through the code. The full start plan is archived for the reference run. Other runs report the same cost but lack a separate pre-search path dump. This is weaker evidence of identical paths than the frozen-panel hash.

The Paris improvement with TACKLE is large. Its advantage changes sign on other maps. The study supports the importance of strong delay rules and does not resolve the authors' population-level claims. Greedy repeated seeding can revisit a hard group, while delay roulette and tabu diversify. The logs do not establish that explanation causally.

## Released learned selectors

We used the [Unified SVM settings](https://github.com/ChristinaTan0704/mapf-lns-unified/blob/d8fab81b25b564fe23c278298ac989f092bbb7d7/docs/svm.md) and [NNS settings](https://github.com/ChristinaTan0704/mapf-lns-unified/blob/d8fab81b25b564fe23c278298ac989f092bbb7d7/docs/nns.md) for the first decision on four random and four empty initial states. The checkpoint names contain “Orig” in that project. They are released reproductions. Benchmark overlap with training cannot be excluded.

- **SVM.** Twenty adaptive proposals, initial weights 1,1,0 and sizes drawn from 2, 4, 8, 16, 32. The released feature function, per-pool scaling, five-decimal feature serialization and linear SVM-light weights are used. We evaluate the linear decision directly. Independent native PP supplies one outcome for each group. Respect ranked retries to the first improving group. This separates first-choice quality from retry availability. The code uses separate PP calls and no wall-time filter. It does not duplicate every detail of the bundled generator's multi-run diagnostics.
- **NNS.** One hundred groups from RandomWalkLarge up to 25 for random, and Random of size 50 for empty. Use the released model in CPU evaluation mode, shortest path and occupancy encoding, and native PBS at the released 20-second cutoff. There were 100 unique valid groups per state. At the first decision, selection counts are all zero. [Original run.py](https://github.com/mit-wu-lab/mapf_neural_neighborhood_search/blob/35968af0aa7a55ba8a7a8901a16b32087c33f435/run.py#L113-L117) uses ≤ for the count filter. [Unified inference](https://github.com/ChristinaTan0704/mapf-lns-unified/blob/d8fab81b25b564fe23c278298ac989f092bbb7d7/nns/run/nns_infer.py#L69-L80) uses <. At equality every score becomes negative infinity and argmax chooses index zero. We replay both decisions on exactly the same candidate order. The released weights still score the groups in both cases.

| Layout | SVM first gains, scenarios 1–4 | SVM with retry | NNS strict mask | NNS inclusive mask |
|---|---|---|---|---|
| Random | 0, 13, 0, 0 | 8, 13, 21, 40 | 38, 30, 30, 79 | 60, 37, 64, 79 |
| Empty | 0, 0, 0, 0 | 33, 9, 6, 23 | 10, 16, 26, 10 | 26, 39, 38, 44 |

The inclusive mask changed the winning index in all eight cases, improved seven outcomes and tied one. The strict mask effect is a concrete implementation discrepancy. It says little about the full reevaluation without later states, histories and trained subsets. Different group sizes and engines prevent reading columns as a leaderboard. [Scores and attempts](raw/learned/) · [summary](tables/learned.csv).

## Solver implementation stress test

On scenario 1 at both stages on each layout, the authors' binaries executed all 219 size-eight groups. Native PP received eight pseudorandom starts per group, 1,752 calls. There were 548 accepted improvements, 917 calls without an accepted improvement and 287 no-path or limited calls. PBS gave 129 accepted improvements, 89 other completed returns and one unresolved return at three seconds. Every accepted witness was independently checked. The unresolved warehouse call later completed with no gain at the published cutoff. [Statuses](tables/native_status.csv) · [retry](raw/challenge/timeout.json.xz).

PBS gains, including incumbent fallback, matched on 205 of 219 groups across implementations. No observed native gain exceeded a controlled upper bound. Different children, priority ties, conflict choice and low-level paths can lead to different completions. A fixed PP source lost 11 on the first maze and five on the later first room state in the independent binary. Other first-scenario transfers in that direction cost zero. Conditional [challenges](tables/challenges.csv) test every primary discordant choice pair plus a size-four restart reversal. The small maze4 difference reversed sign and room2 tied. See [failure analysis](FAILURE_ANALYSIS.md).

## Release changes

[adapt.py](src/adapt.py) changes final-path output, supplies a seeded stream in place of entropy draws in LNS.cpp, restores seed use in Unified PP and generator drivers, and breaks their command loops on EOF. It leaves construction policies and solver acceptance unchanged. [resume_build.py](src/resume_build.py) separately loads a feasible incumbent, records route changes, and optionally substitutes the prerecorded future groups and orders. This instrumented executable is used only for persistence. Neither published stochastic sequences nor native iteration counts are claimed to match bit for bit.
