# Geometric Optimization · Phase 0B

**TERMINATE the single-footprint movement-policy experiment.** Minimum displacement selected the unique shortest accepted translation on all four unwaived boards with repeatable primary repairs. On a fifth board, the same conventional proposal can pass or fail under different KiCad runs. [Read the Phase 0B decision](phase-0b/PHASE_0B_DECISION.md).

[Feasibility ceiling](phase-0b/FEASIBILITY_CEILING.md) · [Per-task results](phase-0b/EXHAUSTIVE_RESULTS.csv) · [Reward disagreement](phase-0b/REWARD_DISAGREEMENT.md) · [Reproduce the experiment](phase-0b/REPRODUCTION.md)

![Movement check for C9 on the power bank](phase-0b/figures/06.png)

[Download the repository ZIP](https://github.com/djbu3/workspace-77/archive/refs/heads/main.zip), extract it and open [MOVEMENT_HEATMAPS.html](phase-0b/MOVEMENT_HEATMAPS.html) in a browser. The [editable SVGs and rendered PNGs](phase-0b/figures/) include all 14 pilots and an alternate-reference comparison. The [site ledger](phase-0b/data/lattice.csv) distinguishes full reports from necessary-condition failures. Only the primary gate decision has full lattice coverage under those tests. Whole-board counts are unavailable for positions rejected early.

## Original Phase 0 findings

The following decision was provisional and is retained with the original audit.

**Decision — PIVOT.** Investigate whether an engineer would want a reported violation corrected before training a system to move components. [Read the research decision](RESEARCH_DECISION.md).

The pilot tested whether verified, transferable movement policies have room to improve on conventional methods. Minimum displacement found every successful board in the comparison. On the 12 targets without a matching project waiver, all five methods improved the same four boards. None cleared a board. The trial restricted movement to one unlocked two-pad surface-mount part per board, with routing held fixed. Broader placement and routing problems remain open.

### Evidence at a glance

| Question | Finding | Supporting evidence |
|---|---|---|
| Can KiCad reproduce the corpus? | 230 of 235 original board counts matched. Five discrepancies remain. | [Dataset audit](DATASET_AUDIT.md) · [Replay totals](evidence/original_summary.json) |
| Which errors warrant a move? | Of 100 deliberately selected markers, 52 were ambiguous and four had verified local improvements without matching waivers. The sample cannot estimate prevalence. | [Taxonomy](FAILURE_TAXONOMY.csv) · [Case records](evidence/cases/) |
| Do later revisions give reliable positive examples? | Of 11 upstream changes, two lowered the error count, two raised it and seven tied. Neither decrease isolated a placement correction. | [Revision comparisons](evidence/history.csv) |
| Do more complex searches help? | All six distinct accepted translations passed a fresh replay. They covered five boards, including one with a matching waiver. | [Baseline results](BASELINE_RESULTS.csv) · [Method totals](evidence/method_summary.csv) · [Verifier](VERIFIER_SPEC.md) |
| What is already known? | Fourteen primary papers include close precedents for evolving repair skills and search strategies. | [Literature review](LITERATURE_REVIEW.md) |

### Explore the cases

[Download the repository ZIP](https://github.com/djbu3/workspace-77/archive/refs/heads/main.zip), extract it, then open [FAILURE_GALLERY.html](FAILURE_GALLERY.html) in a browser. The gallery works offline. Keep the evidence directory beside it to follow the case and experiment links. Case 023 shows a verified move, case 036 shows a matching waiver, and case 041 shows a lower error total concealing a new warning.

### Reproducibility and scope

The audit used KiCad 9.0.8 and [pcb-corpus at the pinned commit](https://github.com/punkfab/pcb-corpus/tree/1e999b4eefd5fdfcc90dc376d2882390245a8e0d). The [family split](evidence/split.csv) reserves 41 boards for final repair evaluation. Those boards received the unchanged-board audit only. No model training or algorithm evolution was performed.

Run `sha256sum -c SHA256SUMS` from the repository root to check the public snapshot. The [environment and reproduction instructions](DATASET_AUDIT.md#environment-and-reproduction) describe the [fresh replay script](scripts/reproduce.sh), its network requirements and the limitations of a clean-host replay. The working directories, executables, original design files, paper PDFs and individual holdout reports are omitted.

See [board provenance and upstream links](evidence/provenance.csv), the [license screen](evidence/licensing.csv) and the [upstream attribution register](https://github.com/punkfab/pcb-corpus/blob/1e999b4eefd5fdfcc90dc376d2882390245a8e0d/ATTRIBUTION.md). Source designs retain their respective terms. Gallery diagrams are derived from the audited geometry and are unsuitable for fabrication.
