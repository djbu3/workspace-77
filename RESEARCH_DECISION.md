# PIVOT

**Stop the proposed recursive self-improvement campaign on this dataset.** There is a real but narrower problem worth testing. Can we distinguish an engineer-wanted geometric correction from a rule, library, fill, or design-intent discrepancy before deciding to move anything?

## Strongest evidence against continuing

**Minimum displacement found every observed local success.** On the 12 placement targets without a matching project waiver, all five approaches passed on the same four boards. Each improvement removed one error. None made a board clean. The fifth raw success for minimum displacement was a diode move on an explicitly listed courtyard pair. A reward based only on the DRC count would have credited that move too. The [case evidence](FAILURE_GALLERY.html#036) and [project match](evidence/matching_exclusions.csv) explain the distinction.

This is a small, restricted development pilot. It cannot rule out a better proposal elsewhere on the grid, coordinated motion, rerouting or benefits on other tasks. It shows no incremental success from more elaborate search within the tested scope. It does not demonstrate transfer or justify the cost of recursive optimization.

### What the comparison measured

From 351 active courtyard markers on 36 audit boards, the [eligibility screen](evidence/eligible.csv) found 166 distinct markers involving an eligible mover. The pilot took one deterministic target per applicable board. That yielded 14 tasks across 12 families. The [frozen verifier](VERIFIER_SPEC.md) protected the original project policies, outline, fixed objects, inventory, routing and connectivity. The search received one submission per method and seed. Reported wins must survive complete-board checks after the same normalization on both sides.

| Method | Nonzero proposals out of 14 | Local passes | Passes without a matching waiver | Newly clean boards |
|---|---:|---:|---:|---:|
| Leave unchanged | 0 | 0 | 0 | 0 |
| Minimum Euclidean displacement | 10 | 5 | 4 | 0 |
| Greedy local search | 11 | 4 | 4 | 0 |
| Simulated annealing, each of seeds 17, 42, 91 | 11 | 4 | 4 | 0 |
| Mixed-integer optimization | 8 | 4 | 4 | 0 |
| Tetris row legalization | 9 | 4 | 4 | 0 |

[Trial rows](BASELINE_RESULTS.csv) and [method totals](evidence/method_summary.csv) include abstentions. All methods reuse the same sites and box-based geometry, so their errors are correlated. The [16 distinct nonzero edits](evidence/unique_checks.csv) yielded [six accepted translations that passed again](evidence/confirmation.csv), including two alternatives for the same capacitor. They cover five boards before the intent screen. The unwaived examples are [C46](FAILURE_GALLERY.html#023), [C16](FAILURE_GALLERY.html#026), [C9](FAILURE_GALLERY.html#030) and [C23](FAILURE_GALLERY.html#037). They are all capacitor movements of at most 0.1 mm under the minimum-displacement method. A few similar wins offer weak evidence for a broadly transferable movement policy. Counting seeds, different methods or nearby markers as independent successes would exaggerate the evidence.

**The verifier can still reward the wrong problem.** Case [041](FAILURE_GALLERY.html#041) is a useful negative control. An apparently improved error count concealed a new narrow copper connection. The stricter checker rejected it. No such check can decide whether an intentional bridge, a connector position or an assembly exception should be changed in the first place.

## Other reasons to stop the current direction

- **The target is weakly specified.** The [full replay](evidence/original_summary.json) matches 230 of 235 original counts. That establishes a reproducible measurement on most boards. The [100-case inspection](FAILURE_TAXONOMY.csv) includes 52 ambiguous cases, 14 with evidence of intent, 16 associated with configuration or state, three electrical issues, 11 unverified geometric candidates and four verified geometric improvements. The purposive sample includes the pilot targets and cannot estimate a population rate.
- **State changes mimic progress.** Six of 11 [selected markers](evidence/refill.csv) disappeared following refill and save with no movement. Some boards acquired other markers. Removing project files changed 46 clean decisions on 194 audit boards. A feedback system could learn to exploit those effects.
- **Revision order is an unreliable label.** Among [11 natural changes](evidence/history.csv), two reduced counts, two increased them and seven tied. One decrease involved changed policy and boundary descriptors. The other involved changed pad net assignments without a detected component move. Neither supports a placement-only supervision claim.
- **The headline novelty is crowded.** [EvoDRC](https://arxiv.org/pdf/2607.20019v1) already initializes skills from a different layout and evolves them with verified repair feedback. [EvoX](https://arxiv.org/pdf/2602.23413v2) adapts search strategies on geometry tasks. [HyperAgents](https://arxiv.org/pdf/2603.19461v2) tests transfer of the improvement mechanism. [PIVOT](https://arxiv.org/pdf/2402.07872v1) supplies a precedent for selecting rendered movement vectors. The [14-paper comparison](LITERATURE_REVIEW.md) identifies the remaining differences and required controls.

## A narrower experiment that could fail

Use original projects with recoverable libraries, fabrication constraints and design-owner evidence. Compare adjacent revisions under **both** rule snapshots, with matched fills and stable net topology. Require a reviewer to identify intended corrections and valid abstentions independently of the optimizer. Include adverse revisions and unresolved cases. Preserve the untouched final families.

The primary endpoint would be the fraction of independent, owner-confirmed opportunities repaired with no collateral failures at a fixed verification budget. Report harmful interventions on exceptions and abstention coverage separately. Compare deterministic rule and provenance triage plus minimum displacement with a stronger local router or multi-object legalizer. Predefine a meaningful effect size and power the study at the family level before accessing held-out outcomes.

Reopen movement-policy research only if independently confirmed residual cases recur across unrelated families and a frozen method improves on the strongest conventional control under equal budgets. If credible corrections cannot be recovered, or simple methods cover them, terminate this line. Recursive improvement would require a further controlled advantage over a fixed updater. No model training, reinforcement learning, fine-tuning, recursive improvement or algorithm evolution was run. The [41-board final partition](evidence/split.csv) remains unused for repair evaluation.
