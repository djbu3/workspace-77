# I01 · INVESTIGATE

**Keep the scientific question. Defer a new learning algorithm.** A group that is valuable to one repair procedure can be poor for another, even after averaging away random priority order. The strongest evidence concerns how often a good repair can be reached. The typical cost of demanding one group that works for both procedures was small on this development sample.

## The result that changes the question

In maze scenario 1, two candidate groups of eight robots were evaluated over every one of their 40,320 priority orders. One always improved the plan and saved at most 51 steps. The other yielded zero improvement under 88.75% of orders but occasionally saved 62. The first wins in expectation with eight independent starts. The second overtakes it at 42. The same geometry, permitted changes and verifier support opposite choices.

In maze scenario 2, every four-robot group was fully enumerated. Raising the number of starts from 18 to 19 changes the optimal PP choice. Executing that new choice under PBS loses 43 steps. The independent PBS release reproduced the loss. More capability in a source procedure can make its recommendation **less portable**. [Exact distributions, witnesses and qualifications](FAILURE_ANALYSIS.md#two-opposite-restart-effects).

![Expected gain over priority orders and paired later costs](figures/witness.png)

A useful next question is **when the probability of reaching a high-quality repair predicts which recommendations will survive a change of solver**. This is a narrower empirical question than whether an agent can generally learn consequences. A maximum gain, an expected gain under a procedure and a good shared decision can all differ. The elementary maximum-of-draws calculation is established mathematics. The novel scientific content, if any, would lie in a reproducible explanation of how this happens in real optimization problems.

## Decision record

| Question | Evidence and judgment |
|---|---|
| Is there headroom? | **Yes, within the observed menus.** At size eight, best PBS gain exceeded the hindsight best first proposal among seven rules by 27.48 steps on average, with a six-layout bootstrap interval of 9.92 to 47.71. The strongest native policy depends on the layout. The comparison does not establish learnable headroom beyond a strong conventional search over many alternatives. |
| Does preference depend on the solver? | **Yes, conditionally.** Six of 48 size-eight states lost gain switching from best-of-eight PP to PBS. Only one of 48 did at size four. Some large effects survived independent implementations and complete enumeration. No knowledge acquired by training was tested. |
| Is it practically important? | **Occasionally large, usually small.** At size eight the forward mean was 0.54 steps [0, 1.29], about 0.014% of plan cost. The reverse mean was 2.01 [0, 4.76], with much of it from one room scenario. A common choice cost 0.25 [0, 0.625] on average. No commercial significance is established. |
| Does it survive strong baselines? | **Mixed.** Most losses shrink with restarts. The primary eight-robot estimate had a within-one common choice on 44/48 states. All six checks after TACKLE had one. Extra PP draws confirmed some failures and exposed selection noise. The original and Unified solver runs were partial reproductions. |
| Does it generalize? | **Unestablished.** At eight the costly transfers occurred only in maze and room. The four other layouts showed zero measured loss despite real selection headroom. One layout per family cannot establish a geometry effect. No validation or final outcomes were used. |
| Is there a mechanism? | **A plausible mechanism has exact examples.** Different frequencies of high-gain orders change preferences. PBS explores a particular priority tree and can miss some excellent total orders. The mapping from geometry to these frequencies has not been explained. |
| Does it persist? | **Sometimes.** All four paired seeds on the first maze retained a penalty after 128 adaptive attempts. Other examples changed sign under different continuations. The family interval for the adaptive forward penalty includes zero. |
| Can the environment be trusted? | **For bounded development claims.** 1,782 primary groups, 1,486 CBS certificates, 296 intervals. Independent route checks, root costs, targeted CP-SAT challenges and replay tests passed where completed. Only 21 of the 48 size-eight menus have a certified maximum. Release filters and timeout sentinels deserve explicit checks. |

The intervals are descriptive resampling ranges over six layout clusters. The evidence falls short of **CONTINUE** because prevalence, meaningful downstream loss and cross-layout prediction remain uncertain. **TERMINATE** would ignore exact reversals and limited power. **PIVOT** is premature because the stronger observation still concerns I01.

## Next decision, without opening later partitions

If a subsequent study is authorized, first freeze a development-only replication plan across more independently chosen layouts. Match density and initial delay where possible. Specify the common-choice tolerance, solver pairs, candidate construction, restart comparison and downstream horizon before observing repairs. Compare order frequencies and priority-search behavior directly. Include non-corridor layouts, alternative deterministic tie rules and strong native optimizers. Seek an explanation that predicts the direction of a switch on new layouts, including where costs are negligible. Make family count and decision precision central to study design.

Advance toward learning only if substantial selection opportunity remains after competitive conventional selection, large losses recur under competent solvers, and a shared decision genuinely imposes consequential quality loss. If groups transfer cheaply, a negative result on the need for solver-specific supervision may be stronger. A reliable rule for when rankings reverse would be valuable even if end-to-end learning is unwarranted. I02 stays independent. I04 stays deferred.

## Evidence trail

- [Findings for A–G and three figures](PRELIMINARY_FINDINGS.md) · [Competing explanations](FAILURE_ANALYSIS.md)
- [Native and learned baseline checks](BASELINE_REPRODUCTION.md) · [Verifier audit](VERIFIER_AUDIT.md)
- [Experimental design](EXPERIMENT_PROTOCOL.md) · [Observation log](EXPERIMENT_LOG.md) · [Environment, reproduction and data dictionary](RESEARCH_ENVIRONMENT.md)
- [Primary tables](tables/pooled_summary.csv) · [Raw records](raw/) · [Source code](src/) · [Step 1](../step1/STEP1_DECISION.md)
