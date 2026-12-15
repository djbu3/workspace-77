"""Generate static figures and export the two complete synchronized plans for inspection."""

import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, Rectangle

from data import M1, M2, OUT, read, world
from witness_audit import exact, orders, unpack

F = Path("figures")
F.mkdir(exist_ok=True)
ink = "#162e45"
teal = "#00786f"
coral = "#c54c29"
gold = "#986301"
gray = "#536b7b"
bg = "#edf3f6"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "axes.edgecolor": "#c3ccd1",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": gray,
        "ytick.color": gray,
        "axes.titlecolor": ink,
        "axes.axisbelow": True,
    }
)


def save(fig, n):
    fig.savefig(F / (n + ".png"), dpi=160, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


def load(n):
    return pd.read_csv(OUT / (n + ".csv"))


def plan():
    d = world(M1)
    x = read(OUT / "g12-t0.json.xz")
    v = load("critical_swaps").iloc[0]
    result = []
    for rank in (v.l, v.r):
        ref = x["refs"][rank]
        g = x["g"]
        plan = d["paths"].copy()
        for a, b in zip(g, ref):
            plan[a] = x["paths"][b]
        result.append(
            dict(
                paths=plan,
                order=[g[j] for j in orders(8)[rank]],
                gain=x["old"] - sum(len(plan[j]) - 1 for j in g),
            )
        )
    return d, result


def trajectory():
    d, both = plan()
    fig = plt.figure(figsize=(12.1, 7.7))
    gs = fig.add_gridspec(2, 2, height_ratios=[2.5, 1.25], hspace=0.45, wspace=0.24)
    fig.text(
        0.08,
        1.01,
        "A two-step shortcut displaces a robot for 60 ticks",
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.08,
        0.967,
        "Maze 1   /   Group 12       •       Same 52 fixed routes       •       Markers show tick 107       •       Coordinates start at zero",
        color=gray,
    )
    for col, entry in enumerate(both):
        ax = fig.add_subplot(gs[0, col])
        ax.set_aspect("equal")
        ax.set_title(
            ("37 first     ·     62 steps saved", "56 first     ·     6 steps saved")[
                col
            ],
            loc="left",
            pad=12,
        )
        for y in range(24, 30):
            for x in range(24, 32):
                color = "#d2dce1" if d["rows"][y][x] not in ".GS" else "#f8fafb"
                ax.add_patch(
                    Rectangle((x - 0.5, y - 0.5), 1, 1, ec="white", fc=color, lw=1.3)
                )
        ax.add_patch(Rectangle((26.5, 25.5), 1, 1, ec=coral, fc="#ffe9d7", lw=2))
        for i, L, H, color in [(56, 102, 114, coral), (37, 43, 48, teal)]:
            p = entry["paths"][i]
            r = p[L : H + 1]
            ax.plot(
                [z % 32 for z in r],
                [z // 32 for z in r],
                color=color,
                ls="--" if i == 37 else "-",
                lw=2.1 if i == 37 else 4,
                alpha=0.92,
                marker=".",
                ms=5,
            )
        if col:
            ax.annotate(
                "",
                xy=(27, 25.12),
                xytext=(27, 26),
                arrowprops=dict(arrowstyle="->", lw=2, color=teal),
            )
        for i, color in [(25, gold), (37, teal), (56, coral)]:
            p = entry["paths"][i]
            c = p[min(107, len(p) - 1)]
            a, b = c % 32, c // 32
            ax.add_patch(Circle((a, b), 0.385, fc=color, ec="white", lw=1.7, zorder=4))
            ax.text(
                a,
                b,
                str(i),
                ha="center",
                va="center",
                color="white",
                fontsize=9.5,
                weight="bold",
                zorder=5,
            )
        ax.set_xlim(23.5, 31.5)
        ax.set_ylim(29.5, 23.5)
        ax.set_xticks(range(24, 32))
        ax.set_yticks(range(24, 30))
        ax.tick_params(length=0, pad=5)
        ax.text(
            27.45,
            28.2,
            (
                "37 stays at its goal.\n56 passes one row above.",
                "56 crosses the goal.\n37 returns at tick 108.",
            )[col],
            ha="left",
            va="center",
            fontsize=10,
            bbox=dict(boxstyle="round,pad=.35", fc="white", ec="none"),
        )
    ax = fig.add_subplot(gs[1, :])
    ax.set_xlim(39, 128)
    ax.set_ylim(-0.6, 2.8)
    for a, b, y, c in [
        (48, 128, 2, teal),
        (48, 49, 1, teal),
        (49, 108, 1, "#a2b8c0"),
        (108, 128, 1, teal),
        (107, 108, 0, coral),
    ]:
        ax.barh(y, b - a, left=a, color=c, height=0.44, align="center")
    ax.set_yticks(
        [0, 1, 2],
        ["56 on the goal if first", "37 if planned second", "37 if planned first"],
    )
    ax.set_xticks([40, 48, 60, 80, 100, 108, 122])
    ax.set_xlabel("Synchronized time step")
    ax.text(
        78.5, 1, "Waits one cell above the goal", fontsize=9.5, ha="center", va="center"
    )
    ax.text(
        76,
        2,
        "Parked at (27, 26)",
        color="white",
        fontsize=9.5,
        ha="center",
        va="center",
    )
    ax.text(105, 0, "Tick 107", ha="right", va="center", color=coral)
    ax.grid(axis="x", color=bg)
    fig.text(
        0.08,
        0.005,
        "Dashed green shows 37’s approach at ticks 43–48. Orange traces 56 at ticks 102–114. Gold marks 25. Gray cells are walls.",
        color=gray,
        fontsize=10,
    )
    save(fig, "trajectory")
    payload = json.dumps(dict(rows=d["rows"], cases=both), separators=(",", ":"))
    (F / "replay.html").write_text(
        Path("src/viewer.html").read_text().replace("__PAYLOAD__", payload)
    )


def curves():
    table = load("menu_curve")
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.3))
    fig.suptitle(
        "More restarts can move a choice toward PBS or away from it",
        x=0.08,
        y=1.08,
        ha="left",
        fontsize=17,
        weight="bold",
    )
    for ax in axs:
        ax.grid(axis="y", color=bg, lw=1.5)
        ax.set_xlabel("Independent PP orders, with replacement")
    m = np.arange(1, 81)
    ax = axs[0]
    for g, c in [(3, teal), (12, coral)]:
        for t, ls in [(0, "-"), (2, "--")]:
            hist = Counter(unpack(read(OUT / f"g{g}-t{t}.json.xz"))[-1])
            vals = [a / b for a, b in (exact(hist, int(j)) for j in m)]
            ax.plot(
                m,
                vals,
                color=c,
                lw=2.2,
                ls=ls,
                label="Group " + str(g) if not t else None,
            )
    ax.set_title("Maze 1   /   Two groups of eight", loc="left")
    ax.set_ylabel("Expected best gain in steps")
    for v in (42, 68):
        ax.axvline(v, ymin=0.18, ls=":", c=gray, alpha=0.7)
        ax.text(v + 1.2, 11, str(v), color=gray, weight="bold")
    ax.text(22, 17, "Dashed lines change\nonly path ties.", color=gray)
    ax.legend(loc="lower right", frameon=False)
    ax = axs[1]
    x = table[(table.state == M2) & (table.k == 4) & table.starts.between(12, 32)]
    ax.set_title("Maze 2   /   Menu of four-robot groups", loc="left")
    ax.plot(x.starts, x.difference, color=ink, marker="o", ms=4, lw=2)
    ax.axhline(0, color=gray, lw=1)
    ax.axvspan(18.5, 32, color="#fceae3", zorder=-2)
    ax.text(22, -2.2, "Group 5 wins under PP.\nPBS gives up 43 steps.", color=coral)
    ax.annotate(
        "+0.0532 at 19",
        xy=(19, 0.0532),
        xytext=(12.1, 1.9),
        color=ink,
        arrowprops=dict(arrowstyle="->", color=ink),
    )
    ax.set_xticks([12, 16, 19, 22, 26, 30, 32])
    ax.set_ylabel("Expected PP gain of group 5 minus group 6")
    ax.set_xlim(11.8, 32.2)
    fig.subplots_adjust(wspace=0.25)
    save(fig, "restarts")


def general():
    z = load("landscapes").query("scope=='primary' and tie==0 and k==8")
    S = load("states").query("stage in ['early','late'] and k==8")
    S = S.groupby("family").mean(numeric_only=True)
    labels = ["city", "warehouse", "maze", "room", "empty", "random"]
    z = z.set_index("block").loc[labels]
    fig, axs = plt.subplots(1, 2, figsize=(11.8, 4.1), sharey=True)
    fig.suptitle(
        "Large priority effects can coexist with zero cost for a shared choice",
        x=0.06,
        y=1.07,
        ha="left",
        fontsize=16,
        weight="bold",
    )
    y = np.arange(6)
    for ax in axs:
        ax.grid(axis="x", color=bg, lw=1.5)
        ax.set_yticks(y, [a.capitalize() for a in labels])
    vals = z.ge20 / z.edges * 100
    axs[0].barh(y, vals, color=teal, height=0.55)
    for j, v in enumerate(vals):
        axs[0].text(v + 0.01, j, f"{v:.3f}%", va="center", fontsize=9.5)
    axs[0].set_xlim(0, 0.76)
    axs[0].invert_yaxis()
    axs[0].set_title("Adjacent swaps costing at least 20 steps", loc="left")
    axs[0].set_xlabel("Percentage of all swaps within a layout")
    vals = S.loc[labels].ex_worst
    axs[1].barh(y, vals, color=coral, height=0.55)
    for j, v in enumerate(vals):
        axs[1].text(
            v + 0.035, j, "0" if v == 0 else f"{v:.3f}", va="center", fontsize=9.5
        )
    axs[1].set_xlim(0, 2.8)
    axs[1].set_title("Smallest worst loss from sharing one group", loc="left")
    axs[1].set_xlabel("Mean shortfall in steps across eight snapshots")
    fig.text(
        0.06,
        -0.075,
        "Eight robots per group. Left counts dependent order pairs. Right compares exact best-of-eight PP expectations with fixed PBS.",
        color=gray,
    )
    save(fig, "layouts")


if __name__ == "__main__":
    trajectory()
    curves()
    general()
