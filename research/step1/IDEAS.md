# Fourteen questions before choosing an algorithm

These are **prospective hypotheses**. None has been tested here. Expected outcomes are judgments to challenge, never data. Each item states the question, uncertainty, stakes, prediction, minimal investigation, baselines, expectation, falsifier, negative-result value, application and strongest objection. The [novelty review](NOVELTY_CHECK.md) records searches and dispositions. The first five received deeper review. Listing a control does not mean a runnable implementation or data access is guaranteed.

**Decision standard.** A useful difference must matter for the chosen endpoint, persist on independent families and exceed measurement uncertainty. Before any future outcome inspection, choose a smallest worthwhile effect in physical or user units with the intended decision maker. An imprecise null is inconclusive. A negative result here means a sufficiently tight bound or a decisive counterexample to the stated claim. Nothing depends on a new synthetic benchmark.

## I01 · When a good choice depends on who carries it out

1. **Question.** Does learning which decisions to reopen recover where an improvement exists or which improvements one particular solver can realize?
2. **Unknown.** [P01–04](LITERATURE.md#p01) compare search systems. [P07](LITERATURE.md#p07) defines an ideal teacher. Their results do not decompose the same set of decisions into opportunity and realized gain.
3. **Why care.** A solver upgrade could silently invalidate labels that looked like geometric knowledge.
4. **Hypothesis.** On independently held-out map families with genuine local opportunity, selecting by another replanner's expected gains incurs greater regret than selecting by independent repeats of the deployment replanner. The excess persists among similarly delayed groups and exceeds the noise in estimating the rankings.
5. **Minimum test.** From fixed feasible plans in existing MAPF suites, cross the same groups with repeated PP, PBS and a completed optimal restricted solve. Select using one set of runs and score on another. No training is needed for the first question.
6. **Baselines.** Exact restricted CBS with fixed outside paths, tuned delay and random-walk rules, adaptive LNS, multi-order PP and PBS. Compare the SVM, neural neighborhood search and TACKLE in the action spaces they actually support.
7. **Expectation.** A mix of stable choices and solver-dependent pockets near interacting bottlenecks. High disagreement among almost equal gains may carry little cost.
8. **Falsifier.** Held-out cross-solver loss is bounded near the within-solver repeat floor, or vanishes under strong priority ordering.
9. **Negative value.** High if a tight bound across distinct solver families justifies reusing teacher data. A single inconclusive grid comparison would be weak.
10. **Use.** Fleet dispatch, repair scheduling, optimization software upgrades.
11. **Best objection.** Differences may reduce to a known defect of naive PP. Include optimized native solvers and an independent MIP check before claiming generality.

## I02 · When two experts both satisfy one CAD request

1. **Question.** Can switching between two accepted reference designs reverse which third-party candidate a metric selects, with a measurable loss in human acceptance?
2. **Unknown.** [P25](LITERATURE.md#p25) reports metric agreement against the requester and independent ratings. The within-request decision under a second acceptable reference is a different comparison.
3. **Why care.** Optimizing similarity may select an implementation style rather than an edit the requester would accept.
4. **Hypothesis.** Among requests with two accepted human solutions and multiple valid third-party outputs, reference-induced selection changes exceed repeat measurement noise and sometimes trade an accepted result for a rejected one. The effect is larger when the human solutions disagree on changed geometry.
5. **Minimum test.** On the published neuralCAD-Edit material, first establish joint coverage and rater identities. Freeze third-party outputs. Switch only the reference and compare the selected output with blinded request-based judgments. Never score a candidate against itself.
6. **Baselines.** Validity first, Chamfer distance, voxel intersection over union, change from the input, deterministic two-reference aggregation. Learned controls include DINOv2 and request-conditioned visual judging. Use independent experts as an external criterion.
7. **Expectation.** Few changes in the overall model league table. Local decisions could be fragile where two edits are both valid.
8. **Falsifier.** Choices agree across references or changed choices remain equivalent to humans within a tight bound. If only one output is valid, there is no selection question.
9. **Negative value.** Medium to high if a reusable range of reliable metrics is established across tasks. Small usable coverage is a feasibility failure.
10. **Use.** CAD copilots, acceptance tests and training-reward design for editable models.
11. **Best objection.** The requester knows private intent. Consensus among evaluators viewing renders may reward plausible but functionally wrong parts.

## I03 · Does a failed attempt teach a different planner?

1. **Question.** Can a failure produced by one geometric motion planner predict which untried high-level plan will work under a different planner?
2. **Unknown.** [P15](LITERATURE.md#p15) localizes conflicts and [P16](LITERATURE.md#p16) reranks using failures. A report mixes geometry, sampling choices and progress information.
3. **Why care.** Reusing historical failure logs across software versions is valuable only if the reusable information can be identified.
4. **Hypothesis.** After controlling for static scene, attempted plan, failure bit and symbolic exclusions, object-specific blocker information transfers better than sampler-specific trace summaries and improves first subsequent success.
5. **Minimum test.** Reuse fixed scene and candidate plans from an existing task-and-motion suite. Cross source and target refiners that share geometry and goal semantics. Measure outcomes of the remaining plans independently. Compare actual, masked and conditionally shuffled evidence.
6. **Baselines.** Symbolic prefix exclusions, deterministic collision checks, backtracking and retry. Learned controls include static plan ranking, a conflict predictor and a SPECTRE-style feedback ranker.
7. **Expectation.** Repeatable obstacles may transfer. A failed random sample may be informative only for the same refiner.
8. **Falsifier.** No advantage over valid deterministic exclusions and the failed-action identity, or transfer is just as strong after shuffling the supposed explanation among matched failures.
9. **Negative value.** Good if it identifies which published feedback effects depend on the generating planner.
10. **Use.** Manipulation, assembly planning and migration of industrial failure logs.
11. **Best objection.** Descriptors can leak search effort or progress. Conditions may have too little common support for a credible comparison.

## I04 · Does a tie today restrict tomorrow's search?

1. **Question.** Among equally optimal local repairs of the same group, does the solver's arbitrary choice change the best achievable next improvement under the same objective?
2. **Unknown.** [Equal-cost conflict bypasses](https://tzin.bgu.ac.il/~felner/2015/SoCS/CBSimpSoCS.pdf) and [neutral walks](https://arxiv.org/abs/1207.4450) are known. The prevalence and consequence of **exactly tied, already feasible** repairs remain unclear in the proposed setting.
3. **Why care.** If identical training rewards hide consequential alternatives, improving the selector alone may miss a source of loss.
4. **Hypothesis.** Ordinary optimal ties lead to different next-step opportunities on unseen layouts, including under an optimized common next-group menu. Some differences survive a strong ordinary continuation.
5. **Minimum test.** On small certifiable subproblems of existing MAPF instances, keep two distinct optimal first solutions when they arise. Apply identical second-group choices by robot ID and compare optimal second outcomes. Include the original first state and a joint reoptimization control.
6. **Baselines.** Canonical tie-breaking, random tied path, conflict avoidance, reservation slack, explicit two-step lookahead and joint optimization. Compare a learned path scorer or a P03-style next-group value estimate against these rules.
7. **Expectation.** Many ties will be immaterial. Differences should concentrate where a retained route blocks a narrow passage.
8. **Falsifier.** Ties are rare, consequences nearly always agree, or standard continuation erases all loss. Changes only in a deliberately weak second menu do not count.
9. **Negative value.** High if tight bounds validate immediate labels under strong future optimization. Low if enumeration rarely completes.
10. **Use.** Coordinated robot routes, manufacturing schedules and other rolling repairs.
11. **Best objection.** A larger joint solve may subsume the entire effect. Artificially prohibiting that control would manufacture the result.

## I05 · What can a proposed observation possibly tell us?

1. **Question.** How much unavoidable decision loss follows from states or candidates that look identical to an existing selector yet require incompatible choices?
2. **Unknown.** [Graph expressivity results](https://arxiv.org/abs/2210.10759) establish possible indistinguishability. The rate and consequence on naturally occurring action menus are separate facts.
3. **Why care.** Models trained on an insufficient observation can plateau even with correct feedback.
4. **Hypothesis.** Exact collisions in a published policy's usable inputs cause meaningful regret after accounting for equally good alternatives, and attachment or conflict features resolve a substantial share.
5. **Minimum test.** Inspect existing observation schemas, then in a later study group naturally identical inputs with aligned action labels. Compare the best common action with each instance's best action. Do not coarsen inputs to create collisions.
6. **Baselines.** Best per-observation lookup, full-information solver, feature rules, published ranker and a richer graph model. Treat verified symmetry as a control.
7. **Expectation.** Pair-only geometry will collide. Realistic rich inputs may be almost unique.
8. **Falsifier.** Exact collisions are absent or their optimal action sets always overlap. A poor trained network alone does not establish an information ceiling.
9. **Negative value.** Low without real collisions. Higher if an existing benchmark's apparent ambiguity is mostly interchangeable optima.
10. **Use.** Sensor design, representation audits and diagnosing failed imitation.
11. **Best objection.** A new feature restriction makes the result tautological. Near-duplicate matching requires extra assumptions that this study cannot justify.

## I06 · A check based on giving the solver more freedom

1. **Question.** Does a learned policy mistake the solver's difficulty with a larger problem for a harmful intervention?
2. **Unknown.** [Local-branching research](https://cdn.aaai.org/ojs/20294/20294-13-24307-1-2-20220628.pdf) studies size choice. Predicted attainable value is a different target.
3. **Why care.** Nested permissions provide a logically checkable label relationship without knowing an optimum.
4. **Hypothesis.** Some reversals in returned quality for nested groups disappear under complete optimization or preservation of the smaller solution, yet remain in predictors fitted to returned gains.
5. **Minimum test.** Compare naturally nested groups on the same incumbent. Check that new variables may stay fixed. Compare returned gains, verified bounds and scores purporting to estimate potential.
6. **Baselines.** Exact solve, smaller-solution warm start, best feasible incumbent, learned radius choice and a P10-style score.
7. **Expectation.** A repair heuristic can get worse. A correctly solved larger feasible region cannot have a worse optimum.
8. **Falsifier.** No meaningful learned reversals beyond noise. An exact reversal invalidates the nesting or the measurement.
9. **Negative value.** Low alone. Valuable as an internal validity check for I01.
10. **Use.** Quality assurance for repair predictors.
11. **Best objection.** A predictor of actual solver behavior should sometimes predict worse performance. Calling it wrong would change the target.

## I07 · Is the real decision the order of repair?

1. **Question.** Does selecting a priority order explain more lost improvement than changing the robot subset?
2. **Unknown.** [P04](LITERATURE.md#p04) reports a replanning difference. Order and subset can interact.
3. **Why care.** It identifies which decision deserves engineering effort.
4. **Hypothesis.** Holding the group fixed and improving order recovers more attainable gain than swapping groups under an ordinary order.
5. **Minimum test.** Cross small existing candidate sets with all orders when tractable. Compare paired gains and the interaction.
6. **Baselines.** Multi-start PP, PBS, CBS, high-delay selection, [learned priority](https://taoanhuang.github.io/files/socs22a.pdf) and P03.
7. **Expectation.** Strong interactions at shared bottlenecks.
8. **Falsifier.** Order choice contributes little once the group is fixed and competent defaults are used.
9. **Negative value.** Modest as a standalone comparison. Useful mechanism test.
10. **Use.** Robot dispatchers and planning systems.
11. **Best objection.** Priority learning already exists, and the apparent winner depends on how each menu is defined.

## I08 · Can a short list transfer when a single winner does not?

1. **Question.** Are sets of near-optimal interventions more stable across tasks than single best labels?
2. **Unknown.** Generalization of promising sets has [direct precedent](https://proceedings.mlr.press/v306/fang26t.html). Only the application to new repair contexts is open here.
3. **Why care.** Tied solutions create arbitrary supervision.
4. **Hypothesis.** At equal set size, a learned shortlist retains more near-optimal actions on new families than rule-based or point-score lists and improves the eventual choice.
5. **Minimum test.** Compare equal-size lists on existing solution menus with completed restricted solves and a common reranker.
6. **Baselines.** Top-ranked heuristic, diversity-aware lists, local branching, ASAP and CL-LNS.
7. **Expectation.** Higher recall may translate into little additional solution quality.
8. **Falsifier.** Equivalent recall and regret at matched list size, or no terminal benefit.
9. **Negative value.** Low unless it overturns a claimed general principle across tasks.
10. **Use.** Decision support in routing or scheduling.
11. **Best objection.** Giving a method more choices mechanically helps. The core proposal already exists.

## I09 · Prediction quality versus the action actually selected

1. **Question.** Can a more accurate dynamics model lead to worse decisions because the planner chooses its errors?
2. **Unknown.** [P17–18](LITERATURE.md#p17) address this closely. The extent of transport to a new planner is less clear.
3. **Why care.** A low average prediction error can hide failures on competitive actions.
4. **Hypothesis.** Regret near the selected candidates predicts closed-loop success more reliably than global prediction error under a planner change.
5. **Minimum test.** Rescore fixed same-state candidate sequences under two published planners in an established control suite and compare against simulator outcomes.
6. **Baselines.** True simulator lookahead, fixed candidate shooting, model predictive control, LeWM, AD-WM and ACA.
7. **Expectation.** Planner-specific regret will be more informative in its home setting.
8. **Falsifier.** No decision advantage over factual error when action distributions and horizons are controlled.
9. **Negative value.** Moderate only with independent cross-planner replication.
10. **Use.** Manipulation and visual control.
11. **Best objection.** This retests the main motivating observation of multiple recent papers.

## I10 · Does the updater itself improve?

1. **Question.** Does a modified search updater help on a new family after stripping away its archive and task-specific solutions?
2. **Unknown.** [Learned evolution strategies](https://arxiv.org/abs/2211.11260) and [P27](LITERATURE.md#p27) show precedents. The geometric version lacks a strong unsolved base task.
3. **Why care.** Persistent gains could reduce repeated manual configuration.
4. **Hypothesis.** A transferred updater alone improves final verified quality over a frozen updater, a distilled rule and retained solutions alone.
5. **Minimum test.** On existing archived algorithm-discovery tasks, swap the updater and archive independently across genuinely new families. Match all access to feedback.
6. **Baselines.** Tuned fixed search, bandit configuration, archive reuse, distilled update, G-LNS, EvoX and Hyperagents where compatible.
7. **Expectation.** Much of the apparent advantage will come from prior candidates and manual initialization.
8. **Falsifier.** Gains disappear after archive removal or under an independent evaluator.
9. **Negative value.** Possible with broad reproduction and an identified attribution error.
10. **Use.** Reusable optimization libraries.
11. **Best objection.** Difficult attribution, direct precedent and no demonstrated residual opportunity in the original pilot.

## I11 · Can revision history identify wanted repairs?

1. **Question.** Does a decrease in violations between revisions identify a corrective edit engineers wanted?
2. **Unknown.** The [prior eleven revisions](EXISTING_EVIDENCE_AUDIT.md) contain mixed policy, net and geometry changes and no independent owner labels.
3. **Why care.** A bad target can encourage changing a deliberate exception.
4. **Hypothesis.** Fixed-policy, unchanged-topology comparisons agree with owner-adjudicated intent more often than raw count drops.
5. **Minimum test.** Only with separately sourced owner-authorized projects, cross both revisions with both rule snapshots and matched normalization. Include accepted exceptions and no-change decisions.
6. **Baselines.** Raw counts, rule and waiver matching, deterministic structural diffs, calibrated tabular triage and a graph classifier using the same allowed features.
7. **Expectation.** Fewer spurious positives but many unresolved decisions.
8. **Falsifier.** No gain at matched coverage, or frequent owner rejection even after controls.
9. **Negative value.** Useful data-audit result with broad independent review. Weak on this archive.
10. **Use.** Design review and repair triage.
11. **Best objection.** Missing ground truth. Absence of a waiver does not imply a wanted correction.

## I12 · When does a portfolio deserve a learned selector?

1. **Question.** Can one predict from existing solver outcome tables whether adaptive selection will beat the best fixed solver on new families?
2. **Unknown.** Oracle complementarity is measurable. How much is learnable from features before solving is separate.
3. **Why care.** It prevents mistaking a perfect hindsight menu for an achievable advantage.
4. **Hypothesis.** Family-stable advantages conditioned on available features predict future selector gains better than the oracle gap alone.
5. **Minimum test.** Retrospective family-held-out analysis of existing ASlib scenarios with nested model choice and censored results handled explicitly.
6. **Baselines.** Single best, virtual best, tuned static schedules, algorithm ranking, regression, ensembles and existing [meta-selection](https://link.springer.com/article/10.1007/s10994-022-06161-4).
7. **Expectation.** Large oracle gaps often overstate predictable differences.
8. **Falsifier.** Feature-conditioned estimates do no better out of family than the raw gap.
9. **Negative value.** Modest given mature benchmark research.
10. **Use.** Solver procurement and configuration.
11. **Best objection.** Requires a genuinely new predictive principle to go beyond routine external validation.

## I13 · Does a better route survive physical execution?

1. **Question.** Can a lower nominal path cost worsen fleet completion because turns and blocking matter?
2. **Unknown.** [EA-LNS](https://arxiv.org/abs/2611.38760) addresses simulation. [ExecTimeNet](https://arxiv.org/abs/2511.21886) includes physical testing. Transfer to another operating facility is the narrower uncertainty.
3. **Why care.** Day-to-day performance is what operators buy.
4. **Hypothesis.** Within a layout, a rotation- and dependency-aware score ranks plans by observed completion more accurately than summed grid costs.
5. **Minimum test.** Compare alternative plans for matched tasks against independently recorded execution or a second validated simulator, preserving the original dispatch constraints.
6. **Baselines.** Sum-of-costs, turn-aware CBS, dependency-graph estimates, EA-LNS and ExecTimeNet with REMAP.
7. **Expectation.** Reversals under congestion.
8. **Falsifier.** No improvement over simple cost and turn counts on unseen facilities.
9. **Negative value.** Potentially useful with real logs, slight with the same simulator.
10. **Use.** Warehouse routing.
11. **Best objection.** Without independent executions this is another proxy comparison, and real paired alternative plans are hard to obtain.

## I14 · Can one cached reference move an entire comparison?

1. **Question.** Can reference reuse reverse which repair policy appears better when all proposed edits are fixed?
2. **Unknown.** [The pilot](EXISTING_EVIDENCE_AUDIT.md) changes a verdict, while different methods chose the same edit. [P29](LITERATURE.md#p29) addresses a broader reliability question.
3. **Why care.** Thousands of observations can share one unstable comparison point.
4. **Hypothesis.** Some policies interact with reference attribution strongly enough that single-reference confidence intervals understate decision uncertainty across reference realizations.
5. **Minimum test.** On separately available replay archives with multiple references and distinct policies, cross each fixed report with each reference for the issue comparison, and analyze full-gate repetitions separately. Retain stable negative and positive controls.
6. **Baselines.** Exact multiset gate, paired and independent references, repeated adjudication and cluster-aware comparisons. Include fixed conventional and learned proposals. A learned issue matcher must face independently adjudicated differences.
7. **Expectation.** Most shared variation may cancel in paired comparisons. Risk is concentrated in method-by-reference interactions.
8. **Falsifier.** Verdict flips occur but paired method differences and uncertainty remain stable across references.
9. **Negative value.** Useful if several evaluation systems bound this risk precisely.
10. **Use.** CAD verification, continuous integration and benchmark design.
11. **Best objection.** One unstable case cannot support policy rankings. The existing evidence lacks the needed cross-product.
