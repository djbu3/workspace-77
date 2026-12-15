"""State, group, family, downstream and reproduction tables. Never resample robot groups."""

from choices import *
from collections import Counter
from itertools import combinations
import pandas as pd
import numpy as np
import sys

T = Path(os.getenv("I01_TABLES", "tables"))
T.mkdir(exist_ok=True)


def save(name, rows):
    df = pd.DataFrame(rows)
    df.to_csv(T / (name + ".csv"), index=False, float_format="%.9g")
    return df


def exact_pp(d, r):
    # Expectation of the largest of r independent draws with replacement.
    z = sorted(a["gain"] for a in d["pp"])
    assert len(z) == 24
    return sum(g * ((i + 1) ** r - i**r) for i, g in enumerate(z)) / 24**r


def closest(state, k, items, orig, m):
    loc = dict(
        state=state,
        family=m["case"][:-1],
        scene=int(m["case"][-1]),
        stage=state.split("-")[1],
        k=k,
        delay=m["delay"],
        soc=m["soc"],
    )
    choose = lambda y: select(state, items, y)
    A, B, E = [values(items, s) for s in "ABE"]
    P = [d["pbs"]["gain"] for d in items]
    L, H = zip(*(d["gain_bounds"] for d in items))
    multi = [exact_pp(d, 8) for d in items] if k == 4 else [mean(q) for q in zip(A, B, E)]
    one = (
        [exact_pp(d, 1) for d in items]
        if k == 4
        else [
            mean(
                [
                    d["pp"][i]["gain"]
                    for part in d["draws"].values()
                    for block in part["refs"]
                    for i in block
                ]
            )
            for d in items
        ]
    )
    a, b, t = choose(A), choose(B), choose(P)
    u = choose(multi)
    combo = [(x + y) / 2 for x, y in zip(multi, P)]
    pc = choose(combo)
    c = choose([(x + y) / 2 for x, y in zip(A, P)])
    exact_best = max(L) == max(H)
    pairs = list(combinations(range(len(items)), 2))
    disjoint = lambda i, j: L[i] > H[j] or L[j] > H[i]

    def loss(ix, y=P):
        return max(y) - y[ix]

    def origins(index):
        return orig[index]["origin"]

    def subset(key):
        return [i for i in range(len(items)) if any(o.startswith(key) for o in origins(i))]

    def reduced(indices):
        i = max(indices, key=lambda j: (A[j], seed("tie", state, items[j]["g"])))
        return max(P[j] for j in indices) - P[i]

    rules = ["top", "random", "delay", "RandomWalk", "RandomWalkProb", "Intersection", "Adaptive"]
    proposals = {}
    for key in rules:
        # Keep the first eligible group per rule, falling back to top only if none reached size.
        indices = [
            i for i in range(len(items)) if any(o.rstrip("0123456789") == key for o in origins(i))
        ]
        proposals[key] = indices[0] if indices else 0
    gain = lambda i, j: E[i] - E[j]
    out = dict(
        loc,
        groups=len(items),
        pick_A=a,
        pick_B=b,
        pick_PBS=t,
        pick_common=c,
        pp_held=E[b],
        pbs_best=max(P),
        pp_best=max(multi),
        certified_best=exact_best,
        menu_low=max(L),
        menu_high=max(H),
        zero_pbs=max(P) == 0,
        zero_proven=max(H) == 0,
        zero_possible=max(L) == 0,
        no_spread=max(P) == min(P),
        near_flat=max(P) - min(P) <= 1,
        share_cert=mean(int(d["exact"] is not None) for d in items),
        orderable=mean(int(disjoint(i, j)) for i, j in pairs),
        reversals=mean(int((P[i] - P[j]) * (multi[i] - multi[j]) < 0) for i, j in pairs),
        material_reversals=mean(
            int(
                (P[i] - P[j]) * (multi[i] - multi[j]) < 0
                and abs(P[i] - P[j]) > 1
                and abs(multi[i] - multi[j]) > 1
            )
            for i, j in pairs
        ),
        pick_diff=a != t,
        loss_to_pbs=loss(a),
        loss_to_pp=gain(b, t),
        same_noise=gain(b, a),
        noise_abs=abs(gain(b, a)),
        noise_pbs=0,
        split_pick=a != b,
        repeat_to_pbs=loss(b),
        noise_raw=B[b] - B[a],
        same_on_A=A[a] - A[b],
        pp_bias=A[a] - E[a],
        pct_delay=100 * loss(a) / m["delay"] if m["delay"] else 0,
        pct_soc=100 * loss(a) / m["soc"],
        positive=loss(a) > 0,
        material=loss(a) > 1,
        single_loss=loss(choose(one)),
        multi_loss=loss(u),
        reverse_plugin=loss(t, multi),
        pp1_best=max(one),
        joint=(max(P) + max(multi)) / 2 - max(combo),
        common_eval=(gain(b, c) + loss(c)) / 2,
        common_pbs=loss(c),
        common_pp=gain(b, c),
        common_exact=any(P[i] == max(P) and multi[i] == max(multi) for i in range(len(P))),
        common_tol=any(loss(i) <= 1 and loss(i, multi) <= 1 for i in range(len(P))),
        worst_common=min(max(loss(i), loss(i, multi)) for i in range(len(P))),
        pbs_gap_min=max(L) - max(P),
        pbs_gap_max=max(H) - max(P),
        pp_gap_min=max(L) - max(multi),
        pp_gap_max=max(H) - max(multi),
        cbs_pick_loss_min=min(loss(i) for i in range(len(P)) if H[i] >= max(L)),
        cbs_pick_loss_max=max(loss(i) for i in range(len(P)) if H[i] >= max(L)),
        oracle_rule_gap=max(P) - max(P[i] for i in proposals.values()),
        pp_rule_gap=max(multi) - max(multi[i] for i in proposals.values()),
        leave_top=reduced([i for i in range(len(P)) if i != 0]),
        walk_union=reduced(subset("RandomWalk")) if subset("RandomWalk") else None,
        no_nested=reduced([i for i in range(len(P)) if i not in subset("nested")]),
        same_menu5=reduced(list(range(5))),
        pp1_sample_loss=loss(choose(values(items, "A", 1))),
    )
    for key, j in proposals.items():
        out["pbs_" + key] = P[j]
        out["pp_" + key] = multi[j]
    # Nested sets are matched to the first three baseline decisions only.
    if k == 8:
        out["nested3"] = reduced([subset("nested" + str(j))[0] for j in range(3)])
    for rule in ["short", "long", "delay", "id"]:
        iv = [d["pp"][d["priority"][rule]]["gain"] for d in items]
        out[rule + "_loss"] = loss(choose(iv))
    # Evaluate independent PP→PBS and PP→PP noise for both disjoint selection panels.
    for r in [1, 2, 4, 8]:
        out["orders" + str(r)] = (
            loss(choose([exact_pp(d, r) for d in items]))
            if k == 4
            else loss(choose(values(items, "A", r)))
        )
    details = []
    for j, d in enumerate(items):
        details.append(
            dict(
                loc,
                index=j,
                origin="|".join(origins(j)),
                ids=" ".join(map(str, d["g"])),
                old=d["old"],
                A=A[j],
                B=B[j],
                E=E[j],
                PP1=one[j],
                PP8=multi[j],
                PBS=P[j],
                gain_lo=L[j],
                gain_hi=H[j],
                certified=d["exact"] is not None,
                cbs_status=d["cbs"]["status"],
                pbs_status=d["pbs"]["status"],
                root=d["cbs"].get("root_lb"),
                paired_pp_loss=loss(j, multi),
                paired_pbs_loss=loss(j),
                shortfall_pp_min=L[j] - multi[j],
                shortfall_pbs_min=L[j] - P[j],
                best_observed_order=max(x["gain"] for x in d["pp"]),
            )
        )
    return out, details


def summarize(df, cols, tag):
    fam = df.groupby(["k", "stage", "family"])[cols].mean().reset_index()
    save(tag + "_families", fam)
    allrows = []
    gen = np.random.default_rng(101)
    for (k, stage), x in fam.groupby(["k", "stage"]):
        for field in cols:
            a = x[field].dropna().to_numpy(dtype=float)
            if not len(a):
                continue
            draws = gen.choice(a, (10000, len(a))).mean(axis=1)
            lo, hi = np.quantile(draws, [0.025, 0.975])
            loo = [np.delete(a, i).mean() for i in range(len(a))] if len(a) > 1 else [a[0]]
            allrows.append(
                dict(
                    k=k,
                    stage=stage,
                    measure=field,
                    families=len(a),
                    estimate=a.mean(),
                    low=lo,
                    high=hi,
                    loo_min=min(loo),
                    loo_max=max(loo),
                )
            )
    save(tag + "_summary", allrows)


def panel():
    states = []
    detail = []
    follow = []
    foreign = []
    for file in sorted((R / "sipp").glob("*.xz")):
        z = read(file)
        s = z["state"]
        m = read(R / "menus" / file.name)
        for k in [4, 8]:
            items = [x for x in z["groups"] if len(x["g"]) == k]
            row, gs = closest(s, k, items, m["menus"][str(k)], m)
            states.append(row)
            detail.extend(gs)
        meta = {i: row[i] for i in ["family", "stage", "k", "state"]}
        if (R / "follow" / file.name).exists():
            trace = read(R / "follow" / file.name)
            rec = meta.copy()
            for target, x in trace["branches"].items():
                a, b = x["ids"]
                rec[target + "_0"] = x["immediate"]
                for method in ["adaptive", "fixed"]:
                    for h in [16, 64, 128]:

                        def cost(v):
                            return trace["runs"][v][method]["progress"][h - 1]

                        rec[f"{target}_{method}_{h}"] = 0 if a == b else cost(a) - cost(b)
            assert rec["toPBS_0"] == row["loss_to_pbs"]
            follow.append(rec)
        if (R / "unified" / file.name).exists():
            y = read(R / "unified" / file.name)
            pu = y["pbs"]
            pp = y["pp"]["results"]
            assert [x["g"] for x in pu] == [d["g"] for d in items]
            v = [x["gain"] for x in pu]
            vi = [d["pbs"]["gain"] for d in items]
            w = [max(x["gain"] for x in pp[j : j + 8]) for j in range(0, len(pp), 8)]
            j = select(s, items, v)
            foreign.append(
                dict(
                    meta,
                    n=len(v),
                    agree=mean(int(a == b) for a, b in zip(v, vi)),
                    pbs_best=max(v),
                    own_best=max(vi),
                    source_loss=max(v) - v[row["pick_A"]],
                    pbs_switch=max(v) - v[row["pick_PBS"]],
                    own_loss=row["loss_to_pbs"],
                    native_pp8_best=max(w),
                    native_pp8_loss=max(v) - v[select(s, items, w)],
                    native_to_pp=values(items, "E")[row["pick_B"]] - values(items, "E")[j],
                    unresolved=sum(
                        a["reason"] not in ["accepted", "no_accepted_proposal"] for a in pu
                    ),
                    n_pp=len(pp),
                    pp_unresolved=sum(
                        a["reason"] not in ["accepted", "no_accepted_proposal"] for a in pp
                    ),
                    above_cert=sum(
                        v[i] > d["gain_bounds"][1] or w[i] > d["gain_bounds"][1]
                        for i, d in enumerate(items)
                    ),
                )
            )
    df = save("states", states)
    save("groups", detail)
    cols = list(df.columns)[12:]
    summarize(df, cols, "states")
    if follow:
        g = save("follow", follow)
        summarize(g, list(g.columns)[4:], "follow")
    if foreign:
        save("foreign", foreign)
    print(
        df.groupby(["k", "stage"])[
            ["loss_to_pbs", "loss_to_pp", "same_noise", "joint", "common_eval", "oracle_rule_gap"]
        ]
        .mean()
        .round(3)
        .to_string()
    )


if __name__ == "__main__":
    panel()
