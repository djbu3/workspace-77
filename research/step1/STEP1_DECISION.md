# Step 1 decision

**Close the original KiCad movement-policy project. Prioritize a study of whether intervention choices transfer when the solver changes.** The evidence supports investigating a question. It does not establish that a learned selector will beat conventional search, or that a new model is needed.

## The question worth asking

> When an agent learns which part of a problem to change, how much of what it learns is true about the problem, and how much depends on the algorithm that carries out the change?

Imagine a dispatcher reopening the routes of a few robots in a crowded warehouse. One group has a large possible improvement, but a priority planner sends the first robot through the passage needed by the rest. Another group offers a smaller improvement that almost every planner finds. A training log can quite reasonably teach the dispatcher to pick the second group. If the company changes its planner, that lesson may become wrong.

The research opportunity is to **measure the cost of using the same choice across different solvers**. A conventional algorithm, a model trained from examples and a policy improved through interaction all face this question. It also matters commercially. Can a company keep the examples used to train a dispatcher after replacing its planning engine? This is a plausible product decision. Its economic value is unmeasured.

### Why this question survived

The word *oracle* hides a consequential difference in published work. [Huang et al.](https://taoanhuang.github.io/files/aaai22.pdf) rank sampled groups by what a replanner returns. [Sonnerat et al.](https://arxiv.org/abs/2107.10201) describe an ideal teacher that can find a group containing the best attainable next assignment. Both are sensible. The two teachers can disagree with entirely correct verification.

There is a real empirical tension. [A unified comparison](https://arxiv.org/html/2407.09451v2) found limited advantage for earlier supervised selectors, even per iteration. [TACKLE](https://thomyphan.github.io/files/2026-aaai-preprint1.pdf) reports large-scale gains and a map on which it did not beat the baselines. [The original MAPF-LNS study](https://www.ijcai.org/proceedings/2021/0568.pdf) already compared heuristic and exact replanning. Those results do **not** establish that solver-dependent labels explain the disagreement. The proposed study could rule that explanation out.

### The one comparison that could change the decision

For the same starting plan and candidate robot groups, separate the best attainable repair, the expected result of each deployed planner, and the result of one trial. Then ask two questions.

1. **What is lost by reusing one planner's preferred group with a different planner?** Measure on independent outcomes so that a lucky original trial does not define the target.
2. **What is lost even with the best common choice?** Compare letting each planner choose its own best group with requiring one group that is best on average. A zero gap can coexist with different published rankings. Several good choices may be interchangeable.

| Future evidence | What it would mean | Decision |
|---|---|---|
| Strong rules already capture almost all attainable gain | There is little local headroom, as in the pilot. | Stop the selector project. |
| Source preference transfers poorly but a shared good choice exists | A single teacher or its tie rule loses information. | Investigate labels that preserve alternatives. |
| Even the best shared choice loses meaningful gain under competent solvers | The identity of the planner matters to the decision. | Test whether conditioning on that information improves finished plans on new families. |
| Choices transfer, yet trained selectors lose to rules | The main obstacle lies elsewhere, possibly coverage, representation or training. | Publish a bounded negative result if strong enough. Do not attribute failure to the solver switch. |
| Repeats, censoring or weak ordering explain the effect | The apparent mechanism is unsupported. | Correct the measurement or terminate. |

The comparison uses ordinary decision theory. A credible paper would require a repeatable empirical mechanism, a well-defined boundary on when it matters and a useful prediction for unfamiliar cases. A heatmap of rank changes, a single weak solver or a small improvement against untuned rules would not suffice. [Full design and scoring](RESEARCH_RANKING.md).

## Three surviving directions

| Rank | Direction | Score | First uncertainty to resolve in a later phase |
|---|---|---:|---|
| 1 | **I01** · Transfer across repair solvers | 36/40 | Is there material gain beyond strong conventional choices, and do the same choices remain good after switching solvers? |
| 2 | **I02** · Accepted CAD references | 31/40 | Can choosing one of two accepted expert designs change which third-party edit wins and cost human acceptance? |
| 3 | **I04** · Equal local optima | 29/40 | Do naturally occurring, equally good repairs leave different future opportunities after strong continuation? |

**I02 is the best independent alternative.** [neuralCAD-Edit](https://autodeskailab.github.io/neuralCAD-Edit/) contains genuine expert requests and two human implementations per request. That supplies a better route to studying intent than inferring it from old PCB violations. The [published rates](https://arxiv.org/html/2604.16170v1) imply substantial overlap between accepted human edits, subject to common coverage and rounding. They do not guarantee enough competing AI outputs with meaningful differences in acceptance. Assess coverage first.

**I04 can share I01's evidence.** Two equally short legal reroutes may reserve different parts of a passage. If the next exact replan can change every path on which they differ, the two problems become identical. This gives a falsifiable control on whether retained paths explain future loss. Existing [equal-cost bypasses](https://tzin.bgu.ac.il/~felner/2015/SoCS/CBSimpSoCS.pdf) and [plateau search](https://arxiv.org/abs/1207.4450) make a few interesting examples insufficient.

## Why the earlier pilot should stay closed

The [audit](EXISTING_EVIDENCE_AUDIT.md) supports the [archived decision](https://github.com/djbu3/workspace-77/blob/68d97a2272c36615e367b3f9a44453bf475174ac/phase-0b/PHASE_0B_DECISION.md) under its witness assumptions. Minimum displacement found each unique shortest primary repair on four unwaived tasks. Seven more were blocked under the rules. The unstable eighth negative sometimes passed with the same conventional proposal. There is no demonstrated improvement left in that menu for the original measures.

Two qualifications matter. First, the reported pair-clearance masks are symmetric on exchanging the mover. Asymmetry must be sought in context, restrictions or a different menu. The separate mover ZIP was unavailable. Second, a deterministic reference can represent just one acceptable answer, whereas a changing report can make a fixed answer appear different. The CAD and KiCad questions should stay separate.

## Record and limits

- [Chronological log and search limits](LOG.md) · [Repository evidence](EXISTING_EVIDENCE_AUDIT.md) · [30-paper map](LITERATURE.md)
- [Seven gaps](RESEARCH_GAPS.md) · [Fourteen ideas](IDEAS.md) · [Prior-art challenges](NOVELTY_CHECK.md) · [Scores and investigation designs](RESEARCH_RANKING.md)

The literature search was targeted. Direct Google Scholar and Semantic Scholar search interfaces were inaccessible. Indexed results, arXiv, OpenReview, proceedings, publisher records, author pages and GitHub provided the main evidence. Several recent findings are preprints. I did not access the 41 held-out boards, run experiments, implement algorithms or train models. No work beyond Step 1 has begun.
