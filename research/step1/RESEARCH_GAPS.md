# Where the evidence runs out

**A practical distinction.** A dispatcher selects a group of robots. A planner generates their paths. A checker evaluates those paths. A warehouse then experiences the outcome. Good performance at the fourth step does not, by itself, tell us which earlier step was responsible. Most of the opportunity in this review comes from comparing the steps on the same decision.

References P01–P30 point to the [main literature map](LITERATURE.md). “Established” below means either a logical implication under stated assumptions or an existing body of work. “Observed” identifies a particular study, including contrary findings. A hypothesis is a prediction to test. Speculation has no direct supporting outcome in these sources.

## G1 · Is the value of a choice portable between solvers?

**Established.** Opening a subset of variables defines a new constrained problem. A feasible incumbent remains available if opening means permission to change. The best feasible improvement and what one repair attempt returns can differ. [P01](LITERATURE.md#p01) compares local exact and approximate replanning. [P02](LITERATURE.md#p02) and [P03](LITERATURE.md#p03) supervise from returned outcomes. [P07](LITERATURE.md#p07) describes an ideal local-branching teacher. [P10](LITERATURE.md#p10) uses changed variables and structural tightening.

**Observed.** The learned-selector advantage weakened in [P04](LITERATURE.md#p04), including per-iteration comparisons. That paper also finds better per-iteration progress with priority search in some scenarios. [P05](LITERATURE.md#p05) improves adaptive seed choice elsewhere. [P06](LITERATURE.md#p06) uses two solvers with training for the second. These results concern different selection units, repair methods and state sequences. They do not isolate a cause of the disagreement.

**Unanswered.** If a different solver is installed tomorrow, would it prefer the same set of robots? A global change in average effectiveness is not sufficient to change a choice. Only differences in which subsets lose attainable gain can reverse the ordering. And even a reversal can be harmless among near-ties. **Hypothesis I01** predicts consequential, repeatable differences beyond estimation noise. I06 supplies a one-sided check. The question joins algorithm selection's performance tables with the same-state alternatives used by [P17](LITERATURE.md#p17).

## G2 · Is the reference representing the request, or one valid implementation?

**Established.** [neuralCAD-Edit, §§4.1–4.5](https://arxiv.org/html/2604.16170v1) compares geometric similarity to the requester with separate human judgments of the request and result. [PatchDiff](LITERATURE.md#p28) separates behavioral divergence from incorrectness. [Freitag et al.](https://aclanthology.org/2020.emnlp-main.5/) showed that changing translation references can change agreement with human judgments. Reference bias is already a scientific subject.

**Observed and derived.** For the same 192 CAD requests, Table 1 reports acceptance of 0.82 for requester edits and 0.78 for second-expert edits. Even if the two sets overlapped as little as possible, their intersection would cover roughly 0.82 + 0.78 − 1 = 0.60 of requests, subject to rounding and common coverage. This is a lower bound from reported marginals. It says nothing about geometric difference, hidden defects, availability of two other valid candidates, or how often their human scores separate. The independent editor saw the request without the requester's completed model. The requester may still know more about what was intended.

**Unanswered.** Conditional on two acceptable references, how often would one choose different *third-party* edits, and would that cost anything a human cares about? A metric can separate experts from weak systems at the dataset level but select badly among valid outputs for one job. **Hypothesis I02** concerns this within-job choice. [HistCAD](https://arxiv.org/abs/2602.19171) and [CADEngBench](https://arxiv.org/abs/2608.09296) also show why functional editability requires separate evidence. Never infer manufacturability from a rendered-view score.

## G3 · Can a failure teach something that survives changing the planner?

**Established.** Motion planners that sample possibilities can run out of search without proving infeasibility. [Li et al.](https://slrepo.github.io/pdfs/li2023infeasible.pdf) pursue a geometric proof in a restricted setting. [Conflict-directed planning](https://quimortiz.github.io/ConflictPlanningLGP/) reuses failed prefixes. [P15](LITERATURE.md#p15) predicts conflicting subgraphs. [P16](LITERATURE.md#p16) learns to reorder plans from structured failure evidence and explicitly distinguishes a failed attempt from impossibility.

**Observed.** P16's feedback ablation shows an advantage over a static ranker under its tested conditions. It does not imply that every record is a portable explanation. The [pilot](EXISTING_EVIDENCE_AUDIT.md) had direct rigid-contact obstructions and a verifier-sensitive negative under the same top-level failure outcome.

**Unanswered.** Does a record from one refinement procedure still improve the *next* choice made for another procedure after conditioning on scene, proposed action, failure bit and existing symbolic exclusions? **Hypothesis I03** predicts more transfer for reproducible blocker identities than for sampler traces. If a symbolic rule already extracts all information, a learned explanation has little to add.

## G4 · Do equally good local repairs leave equally good next choices?

**Established.** Equal objective values can conceal different neighborhoods. [Neutrality-based local search](https://arxiv.org/abs/1207.4450) exploits plateaus. [Improved CBS](https://tzin.bgu.ac.il/~felner/2015/SoCS/CBSimpSoCS.pdf) uses equal-cost alternative paths to bypass conflicts. [P24](LITERATURE.md#p24) learns a correction to exact immediate gain. [EA-LNS](https://arxiv.org/abs/2611.38760) explicitly addresses the difference between travel cost and simulated execution.

**Unanswered.** Holding the original objective, first group, first gain and legality fixed, does the *particular optimal repair returned* change what an optimal next local repair can achieve? The previously untouched robots can face different reservations. If the second edit is allowed to redo all first decisions and everything it needs, the difference can vanish. **Hypothesis I04** concerns persistence under credible local continuation, without changing to an execution-time objective. This matters because training a selector can otherwise reward the solver's arbitrary tie breaks.

## G5 · What is hidden by the representation?

**Established.** [Chen et al.](https://arxiv.org/abs/2210.10759) give limits and positive results for graph representations of MIPs. [Rethinking the Capacity of Graph Neural Networks for Branching Strategy](https://proceedings.neurips.cc/paper_files/paper/2024/hash/dff528ce3e1390c88f10bbf5e722a241-Abstract-Conference.html) studies when strong-branching scores can be represented. [FOVEA](https://arxiv.org/html/2609.22350v2) separates layout from learning in neighborhood selection and derives a zero-improvement certificate under its assumptions.

**Observed.** Pair clearance is invariant to exchanging the moving side and negating displacement in the [pilot masks](EXISTING_EVIDENCE_AUDIT.md). This says nothing about how often indistinguishable observations require *incompatible good actions* under a deployed representation. **Hypothesis I05** asks whether these collisions cost enough on existing tasks to explain a policy ceiling. Different demonstrated actions alone prove nothing if several are equally good.

## G6 · Can a checker make a method seem better?

**Established.** Three mechanisms require different controls. An incomplete rule can consistently accept a bad result ([P28](LITERATURE.md#p28)). An unstable comparison can change decisions for fixed inputs ([R27 evidence](EXISTING_EVIDENCE_AUDIT.md)). An optimizer can seek weaknesses in an evaluator ([P30](LITERATURE.md#p30)). No exploitation by a trained policy was observed in the pilot.

**Observed.** [Flaky tests in program repair](https://kui-liu.github.io/papers/qin2021impact.pdf) can alter repairability. [P29](LITERATURE.md#p29) shows that ranking reliability depends on the claim and execution context. Reusing one random reference can create correlation. [Classical paired simulation comparisons](https://pubsonline.informs.org/doi/10.1287/mnsc.41.12.1935) show that correlation may even improve a comparison. A blanket recommendation to eliminate common references would be unjustified.

**Unanswered.** Do different candidate methods interact with the same unstable reference differently enough to change their ordering? **I14** is a research lead only. R27 is one example where conventional methods chose the same move, so it cannot demonstrate this effect. This differs from G2, where both alternatives could be valid and deterministic.

## G7 · Does accumulated experience improve the updater?

[P23](LITERATURE.md#p23), [P26](LITERATURE.md#p26), [P27](LITERATURE.md#p27) and [EvoX](https://arxiv.org/abs/2602.23413) make generic adaptation, co-evolution and meta-level transfer established lines of inquiry. [The learned evolution-strategy study](https://arxiv.org/abs/2211.11260) finds a competitive simplified update. An updater can improve the score by retaining good candidates, adapting to one benchmark or getting more opportunities. **Speculation** is that recursive edits would add durable, independent value on this project's problems. The previous evidence contains no such intervention. A frozen updater, a distilled fixed rule, archive-only reuse and independent evaluation are prerequisites to interpreting such a future claim.

## What the evidence does not warrant

There is no warrant for a PCB repair prevalence estimate, for judging learning by raw marker count, for treating generated boards as natural repair opportunities, for inferring causality from a ranking discrepancy across papers, or for a market-size or profitability forecast. The commercial hypotheses are narrower. A routing company may care whether it must relabel decisions after replacing a solver. A CAD vendor may care whether an automated evaluator rejects changes its users accept. Neither willingness to pay nor deployment impact is established here.
