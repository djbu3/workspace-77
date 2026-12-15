# Literature audit · What remains to discover?

**The broad novelty claim has direct precedents.** EvoDRC already transfers repair skills from another layout and updates them from repair experience. EvoX changes the search procedure for geometric optimization. HyperAgents measures transfer of the procedure that makes improvements. A demonstration stitching these mechanisms together would leave their incremental scientific value unclear.

I reviewed the full texts of 14 primary studies. The search targeted mechanisms that could invalidate novelty, including work outside PCB design. This is a directed review, with no claim of exhaustive coverage. Unrefereed manuscripts carry less evidentiary weight but still disclose prior ideas. [PDF inventory](evidence/papers.csv) and [page counts](evidence/paper_index.csv) identify the examined copies. Every linked arXiv version is the one read. Results below belong to the authors. Table or figure locators permit checking them without rerunning the models. I identify the strongest relevant control by endpoint where comparisons permit it. Different objectives, absent comparators and unmatched budgets are material limitations.

## Board design and placement

### Song et al. · [PCBWorld](https://arxiv.org/pdf/2607.05915v5) · Tables 2–5, 10–12 and Appendix L

**Question and method.** Can engine-level actions and feedback make routing learnable, and can a policy trained on generated boards route real ones? The environment exposes KiCad routing operations, state, masks and feedback. A PPO Transformer, interactive language agents, grid policies and external routers face a common terminal checker.

**Evidence and control.** Two generated families and a real PCBench-derived family of 679 boards. The study compares clean pass, routing progress, potential and time, including single attempts and best-of-five evaluation. Freerouting is the strongest practical control on larger boards. In Table 3 it achieves 0.78 clean pass at five attempts on D3-B against PPO's 0.45. On smaller D3-A PPO leads at five attempts and trails at one.

**Limit and overlap.** Routing-specific filtering, starting from an unrouted board and a generated training distribution differ from protecting an existing routed design. Engine-verified policy transfer and the effect of scale are already central results. A new claim needs a matched single-attempt comparison and a fixed rule scope.

### Lu et al. · [OmniLayout](https://arxiv.org/pdf/2607.03261v3) · §§3–5, Tables 2–3, Appendix C

**Question and method.** Do schematic cues and repeated tool feedback improve component placement? The authors align EAGLE schematics, pads, nets and expert layouts, then compare single-pass prompts with agents able to visualize placements, check overlaps and assess routing.

**Evidence and control.** The resource covers 1,681 real layouts from open hardware sources. The evaluation separates parseability, overlap, boundary violations, wiring proxies, routing and agreement with reference relationships. Table 2's Quilter has the lowest overlap and highest routed fraction among the listed external PnR tools. Chen et al. provide a strong open comparator on reference similarity. Human layouts serve as a reference. Missing pass cells preclude a universal ranking.

**Limit and overlap.** Passing individual metrics can conflict. The input and checks differ from an inherited KiCad board with fixed copper. Visual feedback, iterative legalization and multimodal PCB geometry are established contributions.

### Lim · [Component Centric Placement Using Deep Reinforcement Learning](https://arxiv.org/pdf/2602.23540v1) · Tables I–III, §III

**Question and method.** Can discrete sites around a component support useful passive placement, and does including net identities help? The paper compares simulated annealing, deep Q-learning, advantage actor-critic and a net-conditioned Q-network.

**Evidence and control.** Nine internal digital and power groups extracted from larger PCBs. The study compares estimated wirelength and visual inspection of overlaps and routing conflicts. Annealing is the classical control. A2C is the authors’ strongest general passive-only comparator, with DQN more robust on difficult groups. Net-aware DQN improves wirelength while routing conflicts can worsen.

**Limit and overlap.** These are small, private groups. One double-sided design is forced onto one side. Neither a good wirelength nor favorable visual assessment establishes routed legality. The local passive movement representation itself offers weak novelty.

### Chow, Pui and Young · [Legalization Algorithm for Multiple-Row Height Standard Cell Design](https://cwpui.com/doc/c1.pdf) · §§2–6, Table 1

**Question and method.** Can a newly inserted or resized cell be legalized locally with little displacement? The algorithm enumerates feasible intervals, estimates insertion costs and shifts neighbors subject to rows and power alignment.

**Evidence and control.** Modified ISPD 2015 placement cases with some cells reshaped at constant area. A local integer program solved with lp_solve is the strongest displacement control. They measure average displacement, wirelength change and runtime. The local program improves average displacement at a large runtime cost. Local optimality does not ensure a globally optimal sequence.

**Limit and overlap.** The experiments use modified cell libraries and row sites. PCB courtyards, copper contacts, board edges and assembly constraints are absent. Minimum displacement and mathematical local legalization are prior art and mandatory controls for a claimed movement policy.

## Repair under a checker

### Wu et al. · [EvoDRC](https://arxiv.org/pdf/2607.20019v1) · §§3–4, Tables 3–6

**Question and method.** Can prior design knowledge and evolving layer-specific skills help agents close residual violations? The authors summarize manual repairs on a carry-lookahead adder, divide target blocks into bounded regions, preview edits, check connectivity and DRC, store experience and update skills.

**Evidence and control.** Seven ASAP7 block designs from the DAC26 DRC benchmark, with KLayout and the benchmark connectivity check. They report residual violations, reduction by iteration, per-block outcomes and cost. Frozen transferred skills are the strongest mean ablation in Table 5 at 77.9% average reduction versus 83.6% for the full system. No source skills and no decomposition are separate controls. The abstract's 73.5% figure should not be substituted for the per-block mean.

**Limit and overlap.** Skills adapt on each target and initialization includes manual expert work. There is no equally budgeted, strong classical repair tournament. **This is the most direct threat** to novelty in verified, transferable, self-updating repair. An independent test of a frozen movement strategy on unseen PCB families could still differ.

### Mukherjee et al. · [DRC-Aid](https://arxiv.org/pdf/2607.22761v1) · Tables 1–4

**Question and method.** Does learned selection add value once a deterministic rule engine has enumerated legal geometric edits? The agent selects bundles with history and feedback, with Calibre DRC and layout-versus-schematic checks.

**Evidence and control.** The authors perturb clean FreePDK45 standard cells to obtain 60 interacting repair cases. Table 4 compares strict success, reduction, time and verification calls. Under the shared menu, deterministic ranking achieves 83.3% strict success and Qwen-80B achieves 92.8%. Random, softmax and a separate annealing variant are included. The annealing variant lacks the same connectivity-aware bundling.

**Limit and overlap.** Injected cases and success-conditioned timing constrain inference. These are unsuitable as primary natural-repair evidence here. A deterministic menu can supply most of the gain. A future policy must face exactly that menu and budget.

### Liu et al. · [AgentDRC](https://arxiv.org/pdf/2611.31876v2) · §5, Tables 1–3

**Question and method.** Can structured spatial relations and context selection help agents correct dense violations? Agents filter relevant shapes, reconstruct spatial relations and validate geometric and semantic constraints during iterative correction.

**Evidence and control.** L1 includes hand-built and injected errors. L2 uses residual OpenROAD failures grouped by reasoning complexity. The study estimates pass at one and five from ten samples per task. ReAct with GPT5-mini leads the baseline systems on overall L2 pass at five, 41.9%, versus 55.7% for the proposed GPT variant. Planner–actor decomposition alone performs worse.

**Limit and overlap.** The hard set conditions on another tool’s failures. Repeated attempts and DRC cleanliness do not settle PCB assembly intent. Spatial reasoning, visual context and iterative verified geometric editing already overlap substantially.

## Action representation and learned optimization

### Nasiriany et al. · [PIVOT](https://arxiv.org/pdf/2402.07872v1) · Tables 1–7 and Figure 6

**Question and method.** Can a pretrained vision-language model select continuous actions without task-specific training? Candidate displacement vectors or locations are drawn and indexed on an observation. The model ranks choices, the proposal distribution is refit and the query is repeated or parallelized.

**Evidence and control.** Mobile robot navigation and manipulation, Franka manipulation, offline action comparisons and arrow-perception tests. On the navigation tasks the parallel single-round condition is a particularly strong control, sometimes beating further refinement. The text-coordinate baseline tests modality under comparable calls. Outcomes include task success, steps and coordinate error.

**Limit and overlap.** Rendering, projection, clutter and call count matter. The authors do not establish superiority to trained controllers. This is direct precedent for visual vector prompting. For a board test, the same vectors should also be provided numerically to a deterministic selector.

### Chen et al. · [Learning to Perform Local Rewriting for Combinatorial Optimization](https://arxiv.org/pdf/1810.00337v5) · §§3–4, Figure 5, Tables 1 and 6

**Question and method.** Can a policy learn which region to change and which local rewrite to apply? NeuRewriter learns region values and rule choices from improvement trajectories over hand-defined actions.

**Evidence and control.** Generated Halide expressions, online job scheduling and capacitated vehicle routing. Objectives include expression reduction, job slowdown, tour length and runtime. OR-Tools is a strong shared scheduling and routing control, with exact small routing solutions providing a tighter reference. Z3 and DeepRM address the other tasks. Size and distribution changes probe generalization.

**Limit and overlap.** Domain-specific representations and moves remain engineered. The experiments reuse the formulation across domains with training. They do not demonstrate one frozen cross-domain policy. Picking a problematic object and a local edit is an established decomposition.

### Lange et al. · [Discovering Evolution Strategies via Meta-Black-Box Optimization](https://arxiv.org/pdf/2211.11260v3) · Figures 2–4, §7 and Appendix D

**Question and method.** Can one discover an update rule that generalizes beyond its training functions, including a self-referential training regime? An attention-based strategy updates a search distribution. The outer optimizer tunes this strategy on populations of tasks.

**Evidence and control.** BBOB functions followed by image classification, Brax control and additional game tasks. The authors vary evaluation budget, dimension, population and task diversity. Among tuned controls ASEBO is especially strong on larger-budget hopper and halfcheetah in Figure 3. The comparison also includes OpenES, PGPE, SNES and separable CMA-ES. Outer-loop CMA-ES and self-referential variants test a separate question.

**Limit and overlap.** Continuous objective evaluation omits strict physical constraints and the cost of checking a board. Learning transferable update rules and using learned updates in the outer loop have already been tested.

## Discovery, meta-evolution and recursion

### Novikov et al. · [AlphaEvolve](https://arxiv.org/pdf/2506.13131v1) · Tables 1–3 and §§3–4

**Question and method.** Can program evolution with executable evaluators improve algorithms and constructions? A population database supplies programs and feedback to language models. Proposed code changes pass task-specific evaluation stages.

**Evidence and control.** Geometry and packing problems, matrix multiplication, scheduling and computing kernels. The strongest meaningful comparisons are the previous best construction or tensor rank per instance and the deployed scheduling heuristic for the systems task. Evaluators test feasibility, numerical objectives and system performance. FunSearch is an architectural predecessor. These are heterogeneous comparisons without a single budget-matched baseline.

**Limit and overlap.** Selected discoveries, private systems and evaluator engineering complicate independent efficiency claims. Evolving geometric programs under verification is already demonstrated. Search over programs alone does not isolate recursive improvement.

### Liu et al. · [EvoX](https://arxiv.org/pdf/2602.23413v2) · Figure 1, Tables 1–3 and §6

**Question and method.** Can search improve by evolving the strategy that generates candidates? An inner process evolves solutions. An outer process evaluates strategies over windows of progress and revises generation strategy as progress stalls.

**Evidence and control.** Circle packing, distance and other geometric problems, systems optimization and Frontier-CS algorithm tasks. The paper compares best and mean performance over runs, plus private test scores. AlphaEvolve is the demanding published reference on shared math cases, with no matched published cost. OpenEvolve, ShinkaEvolve and GEPA are direct controls under a common iteration cap. The best control differs by task. On Frontier-CS the reported mean comparison is closest against GEPA.

**Limit and overlap.** Iterations mask differences in inference and evaluation cost. An evolving strategy can exploit a single objective. **Meta-evolution applied to geometry is already claimed**, leaving a need for independent, frozen cross-family transfer with exact cost accounting.

### Zhang et al. · [Darwin Gödel Machine](https://arxiv.org/pdf/2505.22954v3) · §§3–5, Appendix A, Table 1

**Question and method.** Can a coding agent improve its own software using empirical feedback? Agents edit the agent codebase and join an archive. Sampling prior versions enables branching and recovery from poor descendants.

**Evidence and control.** SWE-bench Verified subsets and Polyglot coding exercises. Test suites evaluate patches and the authors also transfer between benchmarks. DGM Greedy is the strongest internal comparator in Table 1 on both benchmarks. Removing self-improvement and replacing open-ended exploration with sequential updates separate two mechanisms.

**Limit and overlap.** Empirical tests are incomplete specifications. Benchmark reuse and grader exploitation remain risks. An archive of board-edit agents that modify their code and pass tests would reuse this mechanism directly.

### Zhang et al. · [HyperAgents](https://arxiv.org/pdf/2603.19461v2) · Figures 2–4, Tables 2–4 and Appendix C

**Question and method.** Can the change-making procedure itself be revised and transferred? A unified program exposes both task and meta agents to editing. The study transfers learned meta procedures and separates the contributions of their components.

**Evidence and control.** Polyglot, paper accept/reject prediction, robotics reward design and Olympiad grading. Selected agents face held-out tasks, with repeated runs, medians, uncertainty intervals and transfer ablations. The manually adapted DGM-custom is the key stronger cross-domain comparator to the original coding-specific DGM. A fresh meta agent and the component transfers in Table 4 are the critical controls for transfer.

**Limit and overlap.** Different task feedback and selection schemes limit extrapolation. Cross-domain self-improvement is already an explicit hypothesis. A claim about recursively improved movement needs to isolate meta-level transfer from task memory, more samples and stronger human initializers.

## Implications for a falsifiable study

| Proposed claim | Closest counterexample | Evidence still needed |
|---|---|---|
| Arrows make local actions learnable | PIVOT, AgentDRC | Identical actions and call budgets with geometry-only, numeric and image inputs |
| DRC feedback yields useful repair | PCBWorld, DRC-Aid, EvoDRC | Real user-wanted corrections under unmodified rules, with a connectivity and intent check |
| Transfer explains improvement | EvoDRC, NeuRewriter, learned evolution strategies | Freeze before family holdout, forbid target adaptation and compare matched menus |
| Recursion adds value | EvoX, DGM, HyperAgents | Freeze the proposer versus freeze the updater, match all evaluations, transfer only the updater |

A study would be informative if credible conventional methods disagree on many independent, expert-confirmed opportunities. Repeated markers on the same footprint cannot provide that evidence. None of these papers establishes that an active marker in this corpus is an engineer-requested move.
