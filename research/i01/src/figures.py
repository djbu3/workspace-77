"""Numerical figures from public result tables. No interpolation of unobserved states."""

import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

T = Path(os.getenv("I01_TABLES", "tables"))
F = Path(os.getenv("I01_FIGURES", "figures"))
F.mkdir(parents=True, exist_ok=True)


def load(name):
    return pd.read_csv(T / (name + ".csv"))


ink = "#172d46"
teal = "#00796d"
orange = "#b44720"
slate = "#4f637b"
gray = "#e7edf3"
mpl.rcParams.update(
    {
        "font.size": 10,
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": slate,
        "ytick.color": slate,
        "axes.edgecolor": gray,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
    }
)
names = ["city", "empty", "random", "warehouse", "room", "maze"]


def title(f, t, sub):
    f.text(0.065, 0.925, t, fontsize=17, weight="bold")
    f.text(0.065, 0.865, sub, fontsize=10.5, color=slate)


def finish(f, n, msg):
    f.text(0.065, 0.04, msg, fontsize=9.5, color=slate)
    f.savefig(F / (n + ".png"), dpi=170, facecolor="white")
    plt.close(f)


df = load("states").query("stage!='alternative' and k==8").copy()
df["col"] = df.scene + (df.stage == "late").astype(int) * 4
fig, axs = plt.subplots(1, 2, figsize=(12.2, 5.4))
fig.subplots_adjust(left=0.135, right=0.965, top=0.69, bottom=0.16, wspace=0.32)
title(
    fig,
    "Most solver switches preserve the immediate gain",
    "Each cell is one frozen decision with eight robots free to move. Values are travel steps lost after switching.",
)
for ax, key, label in zip(
    axs, ["loss_to_pbs", "loss_to_pp"], ["PP with eight starts → PBS", "PBS → PP with eight starts"]
):
    values = df.pivot(index="family", columns="col", values=key).loc[names].values
    ax.set_title(label, loc="left", pad=35, color=ink, fontsize=12, fontweight="bold")
    for i, j in np.ndindex(values.shape):
        q = values[i, j]
        color = (
            "#edf2f6"
            if q == 0
            else "#fbe6d8"
            if q <= 1
            else "#fac094"
            if q <= 5
            else "#b84621"
            if q <= 15
            else "#782413"
        )
        ax.add_patch(Rectangle((j - 0.47, i - 0.47), 0.94, 0.94, facecolor=color))
        ax.text(
            j,
            i,
            "0" if q == 0 else f"{q:g}",
            ha="center",
            va="center",
            fontsize=8.7,
            color="#9badbf" if q == 0 else ink if q <= 5 else "white",
            weight="normal" if q == 0 else "bold",
        )
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(5.5, -0.5)
    ax.set_yticks(range(6), [x.title() for x in names])
    ax.set_xticks(range(8), [1, 2, 3, 4] * 2)
    ax.tick_params(length=0)
    for x, t in [(1.5, "Initial"), (5.5, "After adaptive LNS")]:
        ax.text(x, -0.72, t, ha="center", color=slate, fontsize=10)
    ax.axvline(3.5, color="white", lw=4)
finish(
    fig,
    "switch",
    "Numbers below each panel identify scenarios. PBS is deterministic. PP evaluation averages eight independent best-of-eight batches.",
)
fig, axs = plt.subplots(1, 2, figsize=(12.2, 5.7), gridspec_kw={"width_ratios": [1.3, 1]})
fig.subplots_adjust(left=0.1, right=0.96, top=0.75, bottom=0.20, wspace=0.27)
title(
    fig,
    "A change in restart count can reverse the better choice",
    "Maze scenario 1, initial state. Both curves use every one of the 40,320 priority orders for each of two eight-robot groups.",
)
a, b = axs
x = load("witness_curve")
for key, label, color in [
    ("delay_group", "Group 3  ·  delay sample", teal),
    ("walk_group", "Group 12  ·  random walk", orange),
]:
    a.plot(x.starts, x[key], lw=2.5, label=label, color=color)
a.set(
    xscale="log",
    xlim=(1, 256),
    ylim=(0, 68),
    ylabel="Expected verified gain",
    xlabel="Independent random starts",
)
ticks = [1, 2, 4, 8, 16, 32, 64, 128, 256]
a.set_xticks(ticks, list(map(str, ticks)))
a.minorticks_off()
a.axvline(42, color=slate, ls="--", lw=1)
a.text(44, 8, "42 starts", color=slate)
a.legend(loc="upper left", frameon=False, fontsize=9)
a.grid(axis="y", color=gray)
a.set_axisbelow(True)
traj = load("witness_paths")
for (mode, sd), g in traj.groupby(["mode", "seed"]):
    b.plot(g.step, g.loss, color=teal if mode == "adaptive" else orange, alpha=0.75, lw=1.3)
b.axhline(0, lw=1, color=ink)
b.grid(axis="y", color=gray)
b.set_axisbelow(True)
b.set(xlabel="Subsequent LNS attempts", ylabel="Extra cost after choosing group 3", xlim=(0, 128))
b.set_xticks([0, 32, 64, 96, 128])
b.text(0.02, 1.04, "Adaptive", transform=b.transAxes, color=teal, weight="bold")
b.text(
    0.31, 1.04, "Fixed group and order replay", transform=b.transAxes, color=orange, weight="bold"
)
finish(
    fig,
    "witness",
    "Right panel starts with PBS executing each group. Four shared seeds per continuation mode. This case was selected after observing the reversal.",
)
fig, axs = plt.subplots(1, 2, figsize=(12.2, 5.6), sharey=True)
fig.subplots_adjust(left=0.16, right=0.96, top=0.73, bottom=0.19, wspace=0.12)
title(
    fig,
    "Better groups often exist even when solver choices transfer",
    "Eight-robot groups. Each point is an average over four scenarios on one layout. Higher verified gain is better.",
)
for ax, stage, heading in zip(axs, ["early", "late"], ["Initial", "After adaptive LNS"]):
    q = df[df.stage == stage].groupby("family").mean(numeric_only=True).loc[names]
    y = np.arange(6)
    base = q.pbs_best - q.oracle_rule_gap
    ax.hlines(y, base, q.pbs_best, color="#9bb0bf", lw=2)
    ax.hlines(y, q.menu_low, q.menu_high, color=slate, lw=6, alpha=0.35)
    ax.scatter(base, y, color=teal, s=62, marker="s", zorder=3)
    ax.scatter(q.pbs_best, y, color=ink, s=43, zorder=4)
    ax.scatter(q.pbs_best - q.loss_to_pbs, y + 0.19, marker="^", color=orange, s=44, zorder=4)
    ax.set_title(heading, loc="left", weight="bold", color=ink)
    ax.set_yticks(y, [x.title() for x in names])
    ax.set_ylim(5.6, -0.6)
    ax.set_xlabel("Travel steps saved")
    ax.set_xlim(left=0)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=gray)
for left, color, t in [
    (0.065, teal, "■  Best first rule proposal"),
    (0.30, ink, "●  Best PBS gain"),
    (0.475, orange, "▲  PP choice in PBS"),
    (0.695, slate, "━  Bounds on menu optimum"),
]:
    fig.text(left, 0.06, t, color=color, fontsize=10, weight="bold")
fig.savefig(F / "headroom.png", dpi=170, facecolor="white")
plt.close(fig)
