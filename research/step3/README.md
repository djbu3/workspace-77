# Step 3 · Priority order and the cost of sharing one repair

[Independent audit and reproduction instructions](STEP3_INDEPENDENT_AUDIT.md) · [Scientific decision](STEP3_DECISION.md) · [Interactive replay](figures/replay.html)

Robot 37 reaches its goal at tick 48 either way. If 56 plans first, it reserves that goal at tick 107. Robot 37 has to leave and return. Protecting the goal costs 56 only two extra steps in this case. Other crossings have no viable detour. The distinction changes which robot should have priority locally.

![Verified routes before and after exchanging two priorities](figures/trajectory.png)

Download [the self-contained HTML viewer](figures/replay.html) and open it locally to inspect all 60 robots at any tick. The [mechanism](PRIORITY_ORDER_MECHANISM.md), [adjacent-swap census](ADJACENT_SWAP_ANALYSIS.md) and [counterexamples](COUNTEREXAMPLES.md) show why a local advantage can vanish or reverse.

**INVESTIGATE.** Over 48 primary development snapshots, exact best-of-eight PP and PBS share a size-eight choice within one step of both optima in 44. [Full-menu results](TRANSFER_LOSS_ANALYSIS.md) separate this cost from the effect of copying a single solver’s winner. The study uses only development material from Step 2.
