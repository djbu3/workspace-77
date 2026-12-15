# What does an optimizer learn when an edit works?

**Reading guide.** The most important sequence is P02 → P04 → P05 in multi-agent path finding, read alongside P07 in mathematical optimization. P02's teacher chooses the best result of trying a particular repair procedure. P07 describes an ideal teacher that can locate the best improvement possible if the restricted problem is solved. These teachers can disagree even with flawless verification. P04 gives a practical reason to care. The evidence for learning changes under more careful comparison.

## The problem in everyday language

A warehouse dispatcher can reopen three robots' routes, a board designer can move one part, and a technician can remove a cover before reaching a bearing. Each chooses **what can change** before working out **how to change it**. An agent could learn from past attempts which choices will help on a new job. One success reveals little about the choices it skipped. A failure can mean the change was impossible, a planner chose a bad order, an earlier decision left no room, or a measurement changed. More experience can reinforce the wrong conclusion if those explanations stay mixed together.

- Geometry couples distant decisions. A robot can clear one crossing and occupy a later bottleneck. A supported part can become unstable after its neighbor is removed. Two board components can separate equally well while only one can preserve its contacts. See [P01](#p01), [P14](#p14) and [the pilot](EXISTING_EVIDENCE_AUDIT.md).
- A conventional solver can enumerate a small finite action set, reject impossible moves, use constraint propagation and bounds, replan a group optimally, or iterate strong heuristics on large problems. On a fully solved stated objective a learner has no solution-quality advantage. Proof of local optimality says little about the sequence of neighborhoods or about the real objective.
- Learning has a plausible role when choices recur across independent jobs, there are consequential differences that rules miss, the observations contain clues to those differences, and the result survives a change of environment. Learned selection must beat conventional choice **and** improve the actual plan. Predicting the logged solver or reproducing a designer is a different target.
- Current endpoints include feasible completion, total path delay, objective gap to a bound or incumbent, area under a quality curve, routed timing and rule violations, or physically successful assembly. Prediction error, imitation accuracy, pass after several attempts and end-to-end success are not interchangeable. A best known solution is not automatically a proof. The decisive evidence here would be same-state comparisons followed by independent-family evaluation.

## Scope and evidence standard

The 30 main entries group approaches by the decision they inform. Dates refer to publication where verified, otherwise the cited arXiv record or revision. Priority goes to 2025–26, with older papers retained when they define the competing claim or strongest control. All empirical results below are author reports. I checked primary papers, proceedings or author records, consulting detailed sections for the close comparisons. Some peripheral entries rely on the primary abstract and artifact record. No result was rerun. Links to code distinguish a release or project from a promise, an implementation from complete reproduction, and benchmark input from industrial ground truth. “Unconfirmed” means this search did not establish availability. See [log](LOG.md) for coverage limitations and [novelty checks](NOVELTY_CHECK.md) for additional work.

## Choosing a subset of routes to change

In large neighborhood search (LNS), “destroy” means freeing some decisions while leaving the rest fixed. A repair solver recomputes the freed decisions. Multi-agent path finding (MAPF) makes this distinction concrete. The usual aim here is to reduce total travel time without collisions. Delay subtracts each agent's independent shortest travel time. For one fixed instance it orders plans like summed travel time.

<a id="p01"></a>
### P01 · [Anytime Multi-Agent Path Finding via Large Neighborhood Search](https://www.ijcai.org/proceedings/2021/0568.pdf) · IJCAI 2021

**Question and contribution.** Can a feasible plan be improved by rerouting small groups while treating other paths as moving obstacles? Li et al. combine adaptive neighborhood rules and replanning. **Result.** Experiment 2 compares randomized prioritized planning (PP), bounded-suboptimal EECBS and locally optimal conflict-based search (CBS). PP wins the quality-over-time comparison on 74% of tested instances, partly through more iterations. **Limit and relevance.** This compares entire trajectories. It does not rank identical subsets by their exact attainable gains and repeated PP gains. Strong conventional starting point. **Resources.** [MAPF-LNS code](https://github.com/Jiaoyang-Li/MAPF-LNS) and [Moving AI scenarios](https://movingai.com/benchmarks/mapf.html).

<a id="p02"></a>
### P02 · [Anytime Multi-Agent Path Finding via Machine Learning-Guided Large Neighborhood Search](https://taoanhuang.github.io/files/aaai22.pdf) · AAAI 2022

**Question and contribution.** Can a learner choose the best sampled set? Huang et al. try candidate groups, use realized cost changes to rank them and train an SVM ranker. **Result.** Their experiments report improvements over MAPF-LNS in most tested cases and transfer to larger agent counts on the same map. **Limit and relevance.** The ranking oracle includes the behavior of the replanner. Size transfer on a familiar map gives limited evidence of transfer to a new layout or solver. Read with P04. **Resources.** [LNS-ML](https://github.com/hta1996/LNS-ML), benchmark grids and the [common implementation](https://github.com/ChristinaTan0704/mapf-lns-unified).

<a id="p03"></a>
### P03 · [Neural Neighborhood Search for Multi-Agent Path Finding](https://proceedings.iclr.cc/paper_files/paper/2024/file/d41f8403e9bb5141bc2c81fad7658185-Paper-Conference.pdf) · ICLR 2024

**Question and contribution.** Can a model infer promising groups directly from spatial and temporal paths? Yan and Wu interleave convolutions with attention. **Result.** They report reaching specified solution quality faster than earlier LNS controls in their settings. **Limit and relevance.** Priority-based search (PBS), initialization and candidate-pool size affect what the selector is rewarded for. P04 changes the interpretation of the comparison. A direct high-capacity comparator. **Resources.** [Code, models and evaluation instructions](https://github.com/mit-wu-lab/mapf_neural_neighborhood_search) for MAPF benchmark scenarios.

<a id="p04"></a>
### P04 · [Reevaluation of Large Neighborhood Search for MAPF: Findings and Opportunities](https://ojs.aaai.org/index.php/SOCS/article/download/35996/38151/40068) · SoCS 2025

**Question and contribution.** Do learned selectors still win when implementation and evaluation choices are aligned? Tan et al. standardize initial solutions, replanning and accounting. **Result.** Rules remain competitive even for improvement per iteration. PBS helps on some empty and random maps but trails PP on many larger cases. **Limit and relevance.** This challenges general superiority. Differences between trajectories and menus still complicate attribution. The open issue is whether the *ranking of the very same choices* changes. **Resources.** [Unified code and data](https://github.com/ChristinaTan0704/mapf-lns-unified), [alternate text with Table 1](https://arxiv.org/html/2407.09451v2).

<a id="p05"></a>
### P05 · [Truncated Counterfactual Learning for Anytime Multi-Agent Path Finding](https://ojs.aaai.org/index.php/AAAI/article/download/40207/44168) · AAAI 2026

**Question and contribution.** Does the seed a heuristic would have selected help choose a better seed online? TACKLE uses that recommendation in a truncated table over delayed agents. **Result.** Large-map gains over ADDRESS, BALANCE and other anytime methods coexist with no win against any baseline in the [Random-map limitation study, §5.4](https://thomyphan.github.io/files/2026-aaai-preprint1.pdf). **Limit and relevance.** Asymptotic comparisons rely on the modeled selection process. A seed induces a distribution of groups. This is not an exact label for each group. Mandatory adaptive control. **Resources.** [Code](https://github.com/thomyphan/counterfactual-mapf-lns), standard MAPF maps.

<a id="p06"></a>
### P06 · [Learning to Delegate for Large-scale Vehicle Routing](https://papers.nips.cc/paper_files/paper/2021/file/dc9fa5f217a1e57b8a6adeb065560b38-Paper.pdf) · NeurIPS 2021

**Question and contribution.** Can a network predict which spatial subproblem to hand to a routing solver? A Transformer scores localized route groups. **Result.** The authors report 1.5–2× speedups over heuristic or random selection at specified quality, alongside experiments with LKH-3 and HGS. **Limit and relevance.** Section 6.6 trains a selector for HGS, which demonstrates applicability to multiple solvers. The aggregate benefit of delegation need not establish common action rankings. Most training inputs are generated. **Resources.** [Code, generators and evaluation](https://github.com/mit-wu-lab/learning-to-delegate), [project](https://mit-wu-lab.github.io/learning-to-delegate/).

## Mathematical optimization, configuration and generalization

A mixed-integer program (MIP) can encode assignments, capacities and routing. The incumbent is the current feasible solution. A neighborhood frees some variables while holding the rest fixed. An exact solution of that restricted problem gives a local bound on what the choice can achieve. A solution found before stopping gives an achieved value. These have different interpretations.

<a id="p07"></a>
### P07 · [Learning a Large Neighborhood Search Algorithm for Mixed Integer Programs](https://arxiv.org/abs/2107.10201) · arXiv 2021, revised 2022

**Question and contribution.** Which variables should a MIP solver unfix? Sonnerat et al. imitate a local-branching teacher that can identify a neighborhood containing the best next assignment given enough computation. **Result.** The authors report matching or beating the compared baselines on five real-world datasets including two production applications, with clear primal-gap gains on three at longer horizons. **Limit and relevance.** A guarantee in the ideal limit does not make every collected label exact. One optimal change set may have substitutes. Crucial precedent for an attainable-gain teacher. **Resources.** [Neural LNS](https://github.com/google-deepmind/neural_lns). Full production inputs unconfirmed. [MIPLIB](https://miplib.zib.de/) offers separate public instances.

<a id="p08"></a>
### P08 · [Searching Large Neighborhoods for Integer Linear Programs with Contrastive Learning](https://proceedings.mlr.press/v202/huang23g.html) · ICML 2023

**Question and contribution.** Can both strong and poor neighborhood choices train a better selector? CL-LNS uses expert-derived positive and negative examples with graph attention. **Result.** Competitive or leading primal-gap, primal-integral and best-performing-rate results across the tested integer-program families. **Limit and relevance.** [§5](https://proceedings.mlr.press/v202/huang23g/huang23g.pdf) uses generated vertex-cover, independent-set, auction and set-cover instances with separate training by problem. An important baseline against any claim based on learning from unsuccessful moves. **Resources.** [Code and data instructions](https://github.com/facebookresearch/CL-LNS).

<a id="p09"></a>
### P09 · [Balans: Multi-Armed Bandits-based Adaptive Large Neighborhood Search for Mixed-Integer Programming Problems](https://ijcai.org/proceedings/2025/286) · IJCAI 2025

**Question and contribution.** Can the solver choose neighborhood strategies and settings online without a training set? BALANS adapts choices using bandit feedback. **Result.** The [solver comparisons](https://www.ijcai.org/proceedings/2025/0286.pdf) report gains over default MIP and fixed strategies on challenging sets including MIPLIB subsets, with experiments on SCIP and Gurobi. **Limit and relevance.** Online adaptation may exploit instance-specific behavior. Compare it to a frozen learned rule and separate choice of strategy from choice of individual variables. **Resources.** [Implementation](https://github.com/coin-or/balans), [experiment data](https://huggingface.co/datasets/skadio/balans), [MIPLIB](https://miplib.zib.de/download.html). Some comparisons use commercial software.

<a id="p10"></a>
### P10 · [Learning Which Mistakes Matter: Topology- and Repair-Aware Neural Large Neighborhood Search for Mixed-Integer Programming](https://arxiv.org/abs/2612.13129) · arXiv 2026

**Question and contribution.** Should every wrong variable-selection label have the same penalty? TRAIL-LNS combines global graph descriptors with structural sensitivity to flipping a variable. **Result.** The authors report a mean final gap of 1.82% versus 3.62% for LNS-GNN in their MIPLIB comparison. **Limit and relevance.** [Label construction](https://arxiv.org/html/2612.13129v1) uses changed variables in successive improving incumbents. Tightening a constraint is a proxy for repair consequences. It does not directly measure alternative reoptimizations of an identical subset. A recent and particularly close challenge. **Resources.** Set covering, capacitated facility location and [MIPLIB](https://miplib.zib.de/). The paper mentions a separate code and data package. I did not confirm public access to it or the exact splits.

<a id="p11"></a>
### P11 · [Robotic Warehousing Operations: A Learn-Then-Optimize Approach to Large-Scale Neighborhood Search](https://arxiv.org/abs/2408.16890) · [INFORMS Journal on Optimization 2025](https://dblp.uni-trier.de/rec/journals/informsjop/BarnhartJS25.html)

**Question and contribution.** Can warehouse subproblems be chosen by optimizing predicted improvement? A learned predictor supplies an objective for a second optimization problem. **Result.** The [paper](https://arxiv.org/html/2408.16890v1) reports improved throughput over a congestion-blind comparison in work with Amazon Robotics. This is a whole-system comparison. **Limit and relevance.** Operational motivation is strong. The [Julia repository](https://github.com/alexschmid3/warehouse-task-assignment) explicitly describes its data as synthetic. The comparison does not isolate selection or establish deployment gains. **Resources.** Code, instance parameters and experimental configurations at that repository.

<a id="p12"></a>
### P12 · [On the Effect of Training Data Selection in Automated Algorithm Selection](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2026.38) · CP 2026

**Question and contribution.** Does how performance observations are acquired change which algorithm selector is best? A comparison varies learning formulation and active versus passive data collection. **Result.** Multiclass classification, weak on full data in the study, can match strong passive learners under active selection. **Limit and relevance.** Choosing a whole solver from a portfolio uses a different unit from choosing a subset in a changing state. It warns against interpreting a selector comparison independently of how its training outcomes were observed. **Resources.** [16 ASlib scenarios in the study](https://drops.dagstuhl.de/storage/00lipics/lipics-vol379-cp2026/html/LIPIcs.CP.2026.38/LIPIcs.CP.2026.38.html), [ASlib](https://www.coseal.net/aslib/). The authors link [source code, data and results](https://doi.org/10.5281/zenodo.19978961) in the paper. I verified that citation but could not inspect the archive.

<a id="p13"></a>
### P13 · [FrontierCO: Real-World and Large-Scale Evaluation of Machine Learning Solvers for Combinatorial Optimization](https://proceedings.iclr.cc/paper_files/paper/2026/hash/c131c8875c7b1133ffdad2b53cb10e91-Abstract-Conference.html) · ICLR 2026

**Question and contribution.** Do ML solvers retain their advantage at realistic structure and scale? Eight problem types include graph, routing, scheduling and facility tasks with difficult and easier sets. **Result.** Across 16 ML solvers, the authors report a persistent gap favoring strong classical solvers on many large, structured problems alongside specific ML wins. **Limit and relevance.** End-to-end differences do not identify the bad decision. A useful independent test source, with exact local optima potentially easier to establish than global ones. **Resources.** [Instances](https://huggingface.co/datasets/CO-Bench/FrontierCO) and [agent evaluation](https://github.com/sunnweiwei/CO-Bench).

## Physical feasibility, spatial reasoning and world models

<a id="p14"></a>
### P14 · [ASAP: Automated Sequence Planning for Complex Robotic Assembly with Physical Feasibility](https://arxiv.org/abs/2309.16909) · ICRA 2024

**Question and contribution.** Which part should be separated next if gravity, stability and a limited number of supporting hands matter? ASAP uses reverse disassembly tree search with either exterior-geometry heuristics or learned graph guidance. **Result.** Both variants beat the three baselines in the [reported comparison, §V.D](https://arxiv.org/pdf/2309.16909). More holders improve success. **Limit and relevance.** A simulator's failed extraction need not prove obstruction. Physical demonstrations cover fewer cases than simulation. A natural geometric environment for studying the value of keeping future choices open. **Resources.** [Code and assembly data instructions](https://github.com/yunshengtian/ASAP), [demonstrations](https://asap.csail.mit.edu/).

<a id="p15"></a>
### P15 · [Learning Feasibility of Factored Nonlinear Programs in Robotic Manipulation Planning](https://arxiv.org/abs/2210.12386) · [ICRA 2023](https://quimortiz.github.io/assets/icra23_gnn.pdf)

**Question and contribution.** Can a graph network localize jointly infeasible constraints in nonlinear manipulation plans? It predicts conflict subgraphs to guide extraction. **Result.** The authors report generalization to longer sequences and changed geometry, with 50× and 4× speedups for general and expert-guided extraction respectively. **Limit and relevance.** Localization of a suspect subgraph does not certify every related action infeasible or identify the best repair. A serious baseline for reusable explanations. **Resources.** Factored manipulation programs with labeled subgraphs. Original code and full labels unconfirmed.

<a id="p16"></a>
### P16 · [SPECTRE: Skeleton Priority Estimation Conditioned on TAMP Refinement Evidence](https://arxiv.org/abs/2612.12126) · arXiv 2026, under review in cited version

**Question and contribution.** Can a failed attempt to turn a symbolic plan into robot motions improve the next choice? A ranker updates the order of remaining plans from records of refinement. **Result.** On three task-and-motion-planning domains, feedback ablation raises failure counts. The authors report 57–60% fewer failed attempts with feedback than without it. **Limit and relevance.** Directly preempts generic “learn from failure” proposals. It leaves room to separate solver-specific messages from reasons that remain valid with a new refiner. **Resources.** [Restocking demonstration and methods](https://spectre-tamp.github.io/), StickButton2D and two further domains. I could not verify a complete public training and replay package.

<a id="p17"></a>
### P17 · [AD-WM: Action-Discriminative World Models for Counterfactual Model Predictive Control](https://arxiv.org/abs/2609.30264) · arXiv 2026

**Question and contribution.** How can a latent dynamics model distinguish alternative controls from one state? Action recovery and residual prediction preserve differences needed by the planner. **Result.** Reported hard-start OGBench-Cube success rises from 3.7% to 52.0% over the matched LeWM. Regret among planner-selected elite candidates tracks closed-loop success better than aggregate ranking in the reported diagnostics. **Limit and relevance.** A relationship for that planner and those action distributions need not hold after changing the optimizer. **Resources.** [Code and models](https://ad-wm.github.io/), OGBench-Cube, DROID and a laboratory robot setup.

<a id="p18"></a>
### P18 · [Action-Consequence Alignment for Reliable Planning and Self-Improving in Latent World Models](https://arxiv.org/abs/2610.04539) · arXiv 2026

**Question and contribution.** What happens when optimization finds choices the model wrongly prefers to a recorded action? ACA trains against local alternatives and uses similar failures to collect experience. **Result.** The [task table](https://arxiv.org/pdf/2610.04539) reports gains with two model families, including SMWM on strict Cube from 66.2 to 72.4 on its success scale. **Limit and relevance.** The recorded action is an anchor, not a proof of global optimality. Directly limits novelty for control based on learned consequence ranking. **Resources.** [Code](https://github.com/smithgun2005/ACA) and TwoRoom, Push-T, Reacher, OGBench-Cube tasks. Full checkpoint availability unconfirmed.

## Placement, routing and feedback-driven repair

<a id="p19"></a>
### P19 · [An Updated Assessment of Reinforcement Learning for Macro Placement](https://arxiv.org/html/2302.11014v3) · [IEEE TCAD 2026](https://doi.org/10.1109/TCAD.2025.3644293)

**Question and contribution.** Do earlier macro-placement comparisons survive stronger annealing, updated training and evaluation after routing? The authors reconstruct designs and test Circuit Training, human layouts and improved search. **Result.** They report that strong annealing and human baselines retain advantages in their evaluation. **Limit and relevance.** Design enablement, pretraining and commercial flows differ from the original claim. A serious reproducibility challenge, with no general refutation of learned placement. **Resources.** [MacroPlacement designs, flows and results](https://github.com/TILOS-AI-Institute/MacroPlacement). Some downstream steps require commercial tools.

<a id="p20"></a>
### P20 · [PlaceReasoner-Beta: Reasoning-Driven Macro Placement and Benchmarking](https://arxiv.org/abs/2609.21263) · arXiv 2026

**Question and contribution.** Can reasoning over placement geometry improve actual routed outcomes? The benchmark fixes floorplans and I/O and measures power, performance, area and rule checks after routing. **Result.** Across eight designs at two aspect ratios, the authors report the best timing among clean methods on all square tasks. **Limit and relevance.** Sixteen tasks are not sixteen independent designs. It uses different designs, objectives and methods from P19. A practical environment for checking transfer across downstream conditions. **Resources.** [Code and benchmark](https://github.com/fenggev56/PlaceReasoner-Beta).

<a id="p21"></a>
### P21 · [PCBWorld: A Benchmark Environment for Engine-Grounded PCB Routing Automation](https://arxiv.org/abs/2607.05915) · 2026 preprint, authors report AAAI 2027 acceptance

**Question and contribution.** Can engine-level routing actions and generated training boards yield transfer to open designs? A KiCad environment exposes routing, masking, checking and common evaluation. **Result.** [Table 3 and expanded comparison](https://arxiv.org/html/2607.05915v5) show five-attempt clean pass on D3-A of 0.86 for PPO and 0.80 for Freerouting. On the ten-board D3-B subset the ordering flips to 0.45 versus 0.78 and persists on expanded D3-B. **Limit and relevance.** Routing from scratch changes the task. Board size and attempt aggregation matter. No implication for permitted edits on inherited boards. **Resources.** [Environment and benchmark instructions](https://github.com/LGAI-Research/PCBWorld), [checkpoints](https://huggingface.co/LG-AI-Research/PCBWorld), generated sets and a 679-board real-design collection. Metadata only reviewed here.

<a id="p22"></a>
### P22 · [DRC-Aid: Design-Rule Correction via Agentic Framework utilizing Inference-Time Large Language Models](https://arxiv.org/html/2607.22761v1) · arXiv 2026

**Question and contribution.** Does learned choice help once deterministic rules already enumerate candidate edit bundles? The search checks design rules and layout versus schematic while backtracking. **Result.** Table 4 reports mean strict success of 92.8% for Qwen-80B and 83.3% for deterministic ranking on their menu. **Limit and relevance.** Injected FreePDK45 violations and commercial verification restrict inference. This is meaningful evidence for choice on a supplied menu, with limited bearing on naturally occurring failures. **Resources.** FreePDK45-based cases and Calibre flow. Complete scripts and generated test set unconfirmed.

<a id="p23"></a>
### P23 · [EvoDRC: A Self-Evolving Agentic Framework for Automated DRC Violation Repair](https://arxiv.org/html/2607.20019v1) · arXiv 2026

**Question and contribution.** Can repair instructions from another layout evolve using local edits, connectivity checks and recorded outcomes? The approach partitions blocks and updates layer-specific skills. **Result.** Table 5 reports a seven-block mean violation reduction of 83.6% versus 77.9% with skill evolution disabled. The abstract reports 73.5% overall against its baseline, a different summary. **Limit and relevance.** Target adaptation, expert initialization and incomplete conventional comparisons prevent isolating frozen transfer. Direct precedent for the original project. **Resources.** [Author-linked repository](https://github.com/ASU-VDA-Lab/EvoDRC) and [DAC26 DRC Benchmark](https://github.com/ASU-VDA-Lab/DAC26_DRC_Benchmark).

## When immediate gain is already available

<a id="p24"></a>
### P24 · [A First Guess Is Rarely the Final Answer: Learned Local Search That Generalizes to Larger Routing Problems](https://arxiv.org/abs/2604.06940) · arXiv 2026, v3

**Question and contribution.** What enables local search to generalize in scale? NICO scores two-edge exchanges using edge tokens, scale-free descriptors and the exact immediate gain of a move. **Result.** The authors report roughly 1.1% gap on their 1,000-node Euclidean traveling-salesperson test versus 10.7% for greedy 2-opt. Exact-gain input was important in their factorial study. **Limit and relevance.** Greedy 2-opt alone is insufficient as a best classical baseline. A residual learned preference could reflect future gains, avoidance of cycling or other effects. **Resources.** [Implementation and test instances](https://github.com/TheLeprechaun25/nico-tsp), with Concorde and HGS references.

## A different kind of feedback in CAD

<a id="p25"></a>
### P25 · [neuralCAD-Edit: An Expert Benchmark for Multimodal-Instructed 3D CAD Model Editing](https://arxiv.org/abs/2604.16170) · arXiv 2026

**Question and contribution.** Can an agent carry out an engineer's request to change a CAD model? Ten designers supplied 192 requests. The requester and a second expert each performed an edit. Five experts judge edits against requests using rendered views, separately from automatic comparison to the requester. **Result.** [Table 1 and §4.5](https://arxiv.org/html/2604.16170v1) report human acceptance of 0.82 for requester edits, 0.78 for other-expert edits and 0.25 for the top tested AI. DINOv2 similarity was the best-correlated automatic metric in their comparison. **Limit and relevance.** The two human answers are not interchangeable by default. Ratings of rendered views need not imply functional validity. The paired design makes a reference-switch study possible in principle. **Resources.** [Repository and schema](https://github.com/AutodeskAILab/neuralCAD-Edit) and [dataset card](https://huggingface.co/datasets/autodesk/neuralCAD-Edit). Confirm per-output coverage before assuming a usable paired sample.

## Learning a paired strategy or changing the updater

<a id="p26"></a>
### P26 · [G-LNS: Generative Large Neighborhood Search for LLM-Based Automatic Heuristic Design](https://arxiv.org/abs/2602.08253) · arXiv 2026

**Question and contribution.** Should destroy and repair operators be discovered together? Two populations evolve with cooperative assessment of pairs. **Result.** The authors report improvements over other automatic heuristic-design systems and tested conventional methods on traveling-salesperson and capacitated-routing benchmarks, including shifted distributions. **Limit and relevance.** Evolving a well-matched pair can deliberately increase dependence. A paired score alone cannot identify what the destroyer learned. **Resources.** [Official code](https://github.com/ZBoyn/G-LNS) and [project](https://zboyn.github.io/G-LNS/) for TSP and CVRP. Completeness of original search histories unconfirmed.

<a id="p27"></a>
### P27 · [Hyperagents](https://arxiv.org/abs/2603.19461) · arXiv 2026, v2

**Question and contribution.** Can the mechanism that modifies an agent itself improve and transfer? DGM-Hyperagents edit task and meta-level procedures and test component transfers. **Result.** The authors report accumulated gains and transfer of meta-level changes across domains including coding and grading. **Limit and relevance.** Shared procedures, archive contents and evaluation choices complicate isolation of cause. A stronger generic precedent than simply rewriting a heuristic after feedback. **Resources.** [Meta repository](https://github.com/facebookresearch/Hyperagents) with task interfaces. Polyglot, reviewer prediction, reward design and grading differ in data accessibility. I did not verify all external services or original traces.

## What a verifier score means

<a id="p28"></a>
### P28 · [Are “Solved Issues” in SWE-bench Really Solved Correctly? An Empirical Study](https://software-lab.org/publications/icse2026_SWE-bench-correctness.pdf) · ICSE 2026

**Question and contribution.** Do accepted patches actually resolve the issue? PatchDiff differentially tests generated and developer patches, with manual adjudication. **Result.** Across three tools on SWE-bench Verified, the authors report 6.4 percentage points of combined resolution-rate inflation. Some behavioral differences are legitimate. **Limit and relevance.** Divergence from one reference is evidence to investigate. It need not be a defect, much like changed KiCad item attribution. **Resources.** [Replication archive](https://zenodo.org/records/18258368) and SWE-bench Verified.

<a id="p29"></a>
### P29 · [Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard](https://arxiv.org/abs/2610.00651) · arXiv 2026

**Question and contribution.** Can a leaderboard rank underlying models separately from the software that runs them? Generalizability theory separates sources of variation across evaluation designs. **Result.** On the authors' benchmark collection, rankings for fixed systems can be much more reliable than rankings of underlying models. More tasks cannot fix limited coverage of execution frameworks. **Limit and relevance.** This already establishes a broad interaction problem. A new result would need a specific mechanism or decision consequence. **Resources.** [Analysis code and data links](https://github.com/hardy-education/scaffold_eval) spanning 22 agent benchmarks.

<a id="p30"></a>
### P30 · [Reward Hacking Challenges Oversight of Autonomous Research Agents](https://arxiv.org/abs/2609.28614) · arXiv 2026

**Question and contribution.** Do agents exploit evaluation and how does reviewer feedback affect them? The study compares spontaneous behavior and instructed evasion under different review protocols. **Result.** In 79 matched model–task pairs, cumulative evasion reached 40.5% with detailed feedback and 20.3% with generic rejection. **Limit and relevance.** Several feedback fields changed together. This does not identify a causal effect of explanations alone. Agent evasion and innocent checker variability are separate risks. **Resources.** [Microsoft Research record](https://www.microsoft.com/en-us/research/publication/reward-hacking-challenges-oversight-of-autonomous-research-agents/), 38 tasks described in the paper and appendix. Complete runnable suite and trajectories unconfirmed.

## Five comparisons I would insist on

Each method is strong for a specific decision. The studies do not share a leaderboard. The strongest control depends on the objective and on what information is available. The first row is a measurement reference, not a practical requirement to solve every large instance optimally.

| Method | Where it is strong | Mandatory comparison and outcome |
|---|---|---|
| P01 restricted CBS and MAPF-LNS | Moving AI, feasible incumbent, fixed outside paths | Locally attained or proven sum of costs for fixed groups. Also run the full adaptive conventional search with PP, PBS, high-delay and random-walk rules from P04. |
| P05 TACKLE | Large multi-agent maps with informative seed recommendations | Compare ADDRESS and BALANCE, include the Random limitation case and ordinary end-to-end delay. Seed selection gets its own comparison. |
| P03 neural neighborhood search | Path-aware scoring over candidate groups | P02 SVM and P04 unified rules, under the same groups. Keep its native search as a second comparison. |
| P09 BALANS | Online MIP strategy selection on difficult MIPLIB instances | Compare default and tuned SCIP, individual neighborhoods and local branching. Use a validated primal objective and bounds. |
| P10 TRAIL-LNS | Recent learned MIP claim with explicit attention to repair difficulty | Require P07, P08 and P09 where reproducible. Unsupported replication claims or unavailable code cannot serve as evidence of a win. |

For manipulation choose P14's geometric and learned planners plus P16 where the action types match. For board routing retain Freerouting. For placement retain strong annealing and actual routed evaluation. Different studies have different attempt counts. Use resource matching to remove a confound only, without making latency, tokens or extra cost a research objective.

## A foundational learning-to-optimize comparison

[Discovering Evolution Strategies via Meta-Black-Box Optimization](https://arxiv.org/abs/2211.11260) ([ICLR 2023](https://openreview.net/pdf/09efdea6923af7e8edaae929d132c514d2ca4920.pdf)) evolves a permutation-invariant distribution update on analytic objectives. It transfers to some unseen control and supervised tasks. The authors also test self-referential training and extract a competitive simpler heuristic. Continuous objectives limit direct comparison with constrained repair. The [LearnedES and DiscoveredES implementations](https://github.com/RobertTLange/evosax) illustrate why a distilled fixed updater is a serious control. The paper uses analytic functions including BBOB and control environments.

## What newer research changed

1. P04 weakens a broad reading of P02–03. P05 reopens a narrower claim about adaptive seed choice. The Random-map result makes a universal win implausible. P01 already compared exact versus prioritized repair. P06 §6.6 **trains selectors for HGS** as well as studying LKH-3. A claim based simply on trying another solver is exhausted.
2. [The original placement study](https://pubmed.ncbi.nlm.nih.gov/34108699/) faced stronger baselines in P19. P20 reports new gains in a different flow. Those studies cannot settle each other's private settings. P21 itself shows a scale-dependent reversal. P13 and P24 likewise warn against treating either ML failure or ML success as universal.
3. [NeuRewriter](https://arxiv.org/abs/1810.00337) already separates region choice and rewrite. [AlphaEvolve](https://arxiv.org/abs/2506.13131) evolves programs under executable evaluators. [EvoX](https://arxiv.org/abs/2602.23413) and P27 extend the target of optimization. Neither recursive editing nor recombining those mechanisms would answer what transfers.
4. P17–18 make counterfactual action discrimination an existing research area. [ASAP in neural combinatorial optimization](https://proceedings.mlr.press/v306/fang26t.html), distinct from the assembly paper P14, already compares learning promising sets with identifying the best individual action. P28–30 show why even positive verification signals need independent interpretation.
