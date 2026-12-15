"""Recreate selection, evaluation, conventional comparisons and exact distribution alternatives."""

import re
import sys
from collections import Counter
from itertools import combinations, product

import numpy as np
import pandas as pd

from data import EXTRA, OUT, STATES, read, source, table
from integrity import key
from witness_audit import exact

RULES = [
    "top",
    "random",
    "delay",
    "RandomWalk",
    "RandomWalkProb",
    "Intersection",
    "Adaptive",
]


def gain(x, r):
    if r["status"] != "ok":
        return 0
    return max(0, x["old"] - sum(len(x["paths"][i]) - 1 for i in r["ref"]))


def sampled(state, k, z, menu, d):
    p = d["paths"]
    tie = [key("tie", state, x["g"]) for x in z]

    def pick(a):
        return max(range(len(a)), key=lambda j: (a[j], tie[j]))

    pp = [[gain(x, r) for r in x["pp"]] for x in z]
    pbs = np.asarray([gain(x, x["pbs"]) for x in z])
    A, B, E = [
        np.asarray(
            [
                np.mean([max(sc[i] for i in q) for q in x["draws"][tag]["refs"]])
                for sc, x in zip(pp, z)
            ]
        )
        for tag in "ABE"
    ]
    a, b, s, j = map(pick, [A, B, pbs, A + pbs])
    lo = np.asarray([x["gain_bounds"][0] for x in z])
    hi = np.asarray([x["gain_bounds"][1] for x in z])
    row = dict(
        state=state,
        k=k,
        family=state.split("-")[0][:-1],
        stage=state.split("-")[1],
        groups=len(z),
        pick_A=a,
        pick_B=b,
        pick_PBS=s,
        pick_common=j,
        loss_to_pbs=pbs[s] - pbs[a],
        loss_to_pp=E[b] - E[s],
        same_noise=E[b] - E[a],
        common_eval=(pbs[s] - pbs[j] + E[b] - E[j]) / 2,
        pbs_best=pbs.max(),
        menu_low=max(lo),
        menu_high=max(hi),
        certified_best=int(max(lo) == max(hi)),
        pct_soc=100 * (pbs[s] - pbs[a]) / d["soc"],
        split_pick=int(a != b),
    )
    pool = (
        (A + B + E) / 3
        if k == 8
        else np.array([num / den for num, den in [exact(Counter(y), 8) for y in pp]])
    )
    row["common_tol"] = int(min(np.maximum(max(pool) - pool, max(pbs) - pbs)) <= 1)
    row["joint"] = min(max(pool) - pool + max(pbs) - pbs) / 2
    row["reversals"] = sum(
        (pool[i] - pool[j]) * (pbs[i] - pbs[j]) < 0
        for i, j in combinations(range(len(z)), 2)
    ) / (len(z) * (len(z) - 1) / 2)
    row["noise_rotation"] = np.mean(
        [abs(c[pick(u)] - c[pick(v)]) for u, v, c in ((A, B, E), (B, E, A), (E, A, B))]
    )
    for rule in ["long", "short", "delay", "id"]:
        row[rule + "_loss"] = (
            max(pbs) - pbs[pick([y[x["priority"][rule]] for y, x in zip(pp, z)])]
        )
    items = menu["menus"][str(k)]
    delays = np.asarray([len(v) - 1 - q for v, q in zip(p, menu["shortest"])])

    # Distinct origin strings, deduplicated group IDs retained.
    def options(rule):
        return [
            idx
            for j, idx in sorted(
                (int(o[len(rule) :] or 0), i)
                for i, item in enumerate(items)
                for o in item["origin"]
                if re.fullmatch(rule + "[0-9]*", o)
            )
        ]

    first = []
    allrules = {}
    for rule in RULES:
        ids = options(rule) or [options("top")[0]]
        allrules[rule] = ids
        row["pbs_" + rule] = pbs[ids[0]]
        first.append(ids[0])
    row["oracle_rule_gap"] = max(pbs) - max(pbs[first])
    by_position = [min(v) for v in allrules.values()]
    row["stored_first_gap"] = max(pbs) - max(pbs[by_position])
    row["stored_Adaptive"] = pbs[min(allrules["Adaptive"])]
    row["adaptive_best"] = max(pbs[allrules["Adaptive"]])
    row["walk_best"] = max(pbs[allrules["RandomWalk"] + allrules["RandomWalkProb"]])
    row["all_native"] = max(pbs[sum(allrules.values(), [])])
    row["first_n"] = len(set(first))
    row["pp8_screen"] = pbs[a]
    ranking = dict(
        sum_delay=[sum(delays[x["g"]]) for x in z],
        max_delay=[max(delays[x["g"]]) for x in z],
        long_paths=[x["old"] for x in z],
        random_order=[-v for v in tie],
        pp8=A,
        pp_delay=[q[x["priority"]["delay"]] for q, x in zip(pp, z)],
    )
    for name, metric in ranking.items():
        ids = sorted(range(len(z)), key=lambda i: (metric[i], tie[i]), reverse=True)
        for n in (1, 2, 4, 7, 8, 12):
            row[f"{name}_{n}"] = max(pbs[ids[:n]])
    row["pbs_uniform"] = pbs.mean()
    row["pp_selected_eval"] = E[a]
    row["pp_sample_optimism"] = A[a] - E[a]
    return row, tie, pbs, pool, A, B, E


def probabilities(x):
    lengths = np.asarray([len(p) - 1 for p in x["paths"]] + [0])
    refs = np.asarray(x["refs"])
    g = np.where((refs >= 0).all(1), np.maximum(x["old"] - lengths[refs].sum(1), 0), 0)
    counts = np.bincount(x["seq"], minlength=len(refs))
    return {
        int(v): int(n) for v, n in enumerate(np.bincount(g, weights=counts)) if n > 0
    }


def exact_menu(meta, gs, full, hh, tie, pbs, sample, curves, details):
    state, k = meta["state"], meta["k"]

    def high(a):
        return max(range(len(gs)), key=lambda i: (a[i], tie[i]))

    def low(a):
        return min(range(len(gs)), key=lambda i: (a[i], -tie[i]))

    cnt = sum(hh[0].values())
    assert all(sum(h.values()) == cnt for h in hh)
    for m in (
        range(1, 129)
        if state in ("maze1-early", "maze2-early")
        else (1, 2, 4, 8, 16, 18, 19, 20, 21, 22, 32, 42, 64, 128)
    ):
        den = cnt**m
        scores = [exact(h, m)[0] for h in hh]
        best = high(scores)
        target = high(pbs)
        pdef = [max(scores) - v for v in scores]
        bdef = [int(max(pbs) - v) for v in pbs]
        regret = [max(p, b * den) for p, b in zip(pdef, bdef)]
        squared = [p + b * den for p, b in zip(pdef, bdef)]
        common = low(regret)
        z = dict(
            state=state,
            k=k,
            starts=m,
            best=best,
            pbs=target,
            pp_gain=scores[best] / den,
            margin=(max(scores) - sorted(scores)[-2]) / den,
            forward=bdef[best],
            reverse=pdef[target] / den,
            shared=common,
            worst=regret[common] / den,
            pp_short=pdef[common] / den,
            pbs_short=bdef[common],
            mean_best=min(squared) / (den * 2),
            shared_ids=" ".join(map(str, gs[common]["g"])),
        )
        if state == "maze2-early" and k == 4:
            z.update(
                pp5=scores[5] / den,
                pp6=scores[6] / den,
                difference=(scores[5] - scores[6]) / den,
            )
        else:
            z.update(pp5="", pp6="", difference="")
        curves.append(z)
        if m != 8:
            continue
        pairs = list(combinations(range(len(gs)), 2))
        bad = [
            (a, b)
            for a, b in pairs
            if (scores[a] - scores[b]) * int(pbs[a] - pbs[b]) < 0
        ]
        material = [
            (a, b)
            for a, b in bad
            if abs(scores[a] - scores[b]) > den and abs(pbs[a] - pbs[b]) > 1
        ]
        comparable = sum(scores[i] != scores[j] and pbs[i] != pbs[j] for i, j in pairs)
        meta.update(
            {
                f"ex_{n}": v
                for n, v in z.items()
                if n not in ["state", "k", "shared_ids"]
            }
        )
        meta.update(
            pair_n=len(pairs),
            discord=len(bad),
            comparable=comparable,
            discord_rate=len(bad) / len(pairs),
            material_rate=len(material) / len(pairs),
            pick_changed=int(best != meta["pick_A"]),
            sample_regret=pdef[meta["pick_A"]] / den,
            estimated_common_cost=regret[meta["pick_common"]] / den,
            source_tie_lo=min(b for b, p in zip(bdef, pdef) if not p),
            source_tie_hi=max(b for b, p in zip(bdef, pdef) if not p),
            target_tie_lo=min(p for b, p in zip(bdef, pdef) if not b) / den,
            target_tie_hi=max(p for b, p in zip(bdef, pdef) if not b) / den,
        )
        for t in [0, 1, 2, 5]:
            possible = [i for i in range(len(gs)) if pdef[i] <= t * den]
            meta["within" + str(t)] = int(regret[common] <= t * den)
            meta["possible_loss" + str(t)] = min(bdef[i] for i in possible)
        for i, x in enumerate(gs):
            true = scores[i] / den
            attainable = max(hh[i])
            assert attainable <= x["gain_bounds"][1]
            details.append(
                dict(
                    state=state,
                    k=k,
                    idx=i,
                    ids=" ".join(map(str, x["g"])),
                    A=sample[0][i],
                    B=sample[1][i],
                    E=sample[2][i],
                    pbs=pbs[i],
                    pp8=true,
                    pp1=exact(hh[i], 1)[0] / cnt,
                    pp_max=attainable,
                    pp_max_n=hh[i][attainable],
                    zero_n=hh[i].get(0, 0),
                    better_incumbent=max(0, attainable - x["gain_bounds"][0]),
                    lower=max(x["gain_bounds"][0], attainable),
                    upper=x["gain_bounds"][1],
                    worst=regret[i] / den,
                )
            )


def summarize(frame):
    rows = []
    for k, sub in frame[frame.state.isin(STATES)].groupby("k"):
        comp = sub.groupby("family").mean(numeric_only=True)
        comp.to_csv(OUT / f"layouts{k}.csv")
        index = np.array(list(product(range(6), repeat=6)))
        sample = np.random.default_rng(101).integers(0, 6, (10000, 6))
        for col in comp:
            x = comp[col].to_numpy()
            if not np.isfinite(x).all():
                continue
            lo, hi = np.percentile(x[index].mean(1), [2.5, 97.5])
            a, b = np.percentile(x[sample].mean(1), [2.5, 97.5])
            loo = (x.sum() - x) / 5
            rows.append(
                dict(
                    k=k,
                    metric=col,
                    estimate=x.mean(),
                    low=lo,
                    high=hi,
                    loo_min=min(loo),
                    loo_max=max(loo),
                    seed101_low=a,
                    seed101_high=b,
                )
            )
    table("uncertainty", rows)


def main(full):
    records = []
    curves = []
    details = []
    disagreements = []
    for state in STATES + EXTRA:
        s = source(state)
        doc = read(s / f"sipp/{state}.json.xz")
        menu = read(s / f"menus/{state}.json.xz")
        d = read(s / f"native/{state}.json.xz")
        rep = read(OUT / f"panel/{state}-t0.json.xz") if full else []
        for k in (4, 8):
            z = [x for x in doc["groups"] if len(x["g"]) == k]
            row, tie, pbs, pool, A, B, E = sampled(state, k, z, menu, d)
            if full and (state in STATES or k == 4):
                sub = [x for x in rep if len(x["g"]) == k]
                assert [x["g"] for x in z] == [x["g"] for x in sub]
                exact_menu(
                    row,
                    z,
                    sub,
                    [probabilities(x) for x in sub],
                    tie,
                    pbs,
                    (A, B, E),
                    curves,
                    details,
                )
            records.append(row)
    frame = pd.DataFrame(records)
    frame.to_csv(OUT / "states.csv", index=False)
    if full:
        table("menu_curve", curves)
        table("menu_groups", details)
        summarize(frame)
    # Audit comparisons are deliberately last and never feed a computation.
    ref = pd.read_csv("../i01/tables/states.csv")
    for row in records:
        a = ref[(ref.state == row["state"]) & (ref.k == row["k"])]
        if len(a) != 1:
            continue
        for col in sorted(row.keys() & set(ref.columns)):
            val = a[col].iloc[0]
            if isinstance(row[col], str):
                continue
            if not np.isclose(float(row[col]), float(val), atol=1e-6):
                disagreements.append(
                    dict(
                        state=row["state"],
                        k=row["k"],
                        column=col,
                        archive=val,
                        own=row[col],
                    )
                )
    print("differences", Counter(r["column"] for r in disagreements))
    pd.DataFrame(
        disagreements, columns=["state", "k", "column", "archive", "own"]
    ).to_csv(OUT / "differences.csv", index=False)


if __name__ == "__main__":
    main("--sampled-only" not in sys.argv)
