"""Denominators are fixed menus, dependent permutation edges and layout clusters."""

import numpy as np
import pandas as pd

from data import EXTRA, OUT, STATES, read, source, world


def collect(name):
    s = pd.concat(
        [pd.read_csv(OUT / f"detail/{state}-{name}.csv") for state in STATES + EXTRA],
        ignore_index=True,
    )
    s["layout"] = s.state.str.split("-").str[0].str[:-1]
    s["stage"] = s.state.str.split("-").str[1]
    s["scope"] = np.where(s.state.isin(STATES), "primary", s.stage)
    return s


def blocks(df):
    for (k, scope), p in df.groupby(["k", "scope"]):
        yield k, scope, "all", p
        for label, q in p.groupby("layout"):
            yield k, scope, label, q
        if scope == "primary":
            for label, q in p.groupby("stage"):
                yield k, scope, label, q
            yield k, scope, "without_maze", p[p.layout != "maze"]
            yield k, scope, "without_maze_room", p[~p.layout.isin(["maze", "room"])]


def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT / (name + ".csv"), index=False)


def main():
    groups = collect("groups")
    rows = []
    for tie, sub in groups.groupby("tie"):
        for k, scope, block, x in blocks(sub):
            v = dict(
                k=k,
                scope=scope,
                block=block,
                tie=tie,
                n=len(x),
                flat=(x.nvalues == 1).sum(),
                all_zero=(x.positive == 0).sum(),
                all_positive=(x.positive == x.orders).sum(),
                majority=(x.modesize > x.orders / 2).sum(),
                modal90=(x.modesize >= 0.9 * x.orders).sum(),
                any_big=(x.ge20 > 0).sum(),
                any_flip=(x.flips > 0).sum(),
                any_material=(x.ge2 > 0).sum(),
                median_share=(x.maxmass / x.totalmass).median()
                if (x.totalmass > 0).any()
                else np.nan,
                mean_share=(x.maxmass / x.totalmass).mean(),
                one_dominates=((x.maxmass == x.totalmass) & (x.totalmass > 0)).sum(),
                pair_share=x.maxmass.sum() / max(1, x.totalmass.sum()),
            )
            for name in ("pos", "top"):
                r = x[name + "_rules"]
                e = x[name + "_extra"]
                v.update(
                    {
                        name + "_variable": (r >= 0).sum(),
                        name + "_exact": ((r >= 0) & (e == 0)).sum(),
                        name + "_short": ((r.between(1, 3)) & (e == 0)).sum(),
                        name + "_none": (r == 0).sum(),
                    }
                )
            for j in [
                "edges",
                "orders",
                "completed",
                "positive",
                "changed",
                "ge2",
                "ge5",
                "ge10",
                "ge20",
                "ge50",
                "pairs",
                "pairs_any",
                "pairs_material",
                "pairs_large",
                "flips",
                "both_full",
                "conditional",
                "raw_hidden",
            ]:
                v[j] = x[j].sum()
            rows.append(v)
    save(rows, "landscapes")
    events = collect("events")
    rows = []
    for (tie, kind), sub in events.groupby(["tie", "kind"]):
        for k, scope, block, x in blocks(sub):
            v = dict(k=k, scope=scope, block=block, tie=tie, kind=kind)
            v.update(x.loc[:, "edges":"owner_direct20"].sum().to_dict())
            rows.append(v)
    save(rows, "events")
    keys = ["state", "idx", "k", "i", "j"]
    z = collect("pairs")
    a = z.query("tie==0")
    x = a.merge(
        z.query("tie==3"), on=keys, suffixes=("", "_rev"), validate="one_to_one"
    )
    rows = []
    for k, scope, block, p in blocks(x):
        left_index = p.left > p.right
        r = p.left_rev > p.right_rev
        informative = (p.left != p.right) & (p.left_rev != p.right_rev)
        rows.append(
            dict(
                k=k,
                scope=scope,
                block=block,
                n=len(p),
                effect=(p.effect > 0).sum(),
                retained=((p.effect > 0) & (p.effect_rev > 0)).sum(),
                lost=((p.effect > 0) & (p.effect_rev == 0)).sum(),
                created=((p.effect == 0) & (p.effect_rev > 0)).sum(),
                large=(p.large > 0).sum(),
                large_retained=((p.large > 0) & (p.large_rev > 0)).sum(),
                direction_known=informative.sum(),
                reversed=((left_index != r) & informative).sum(),
            )
        )
    save(rows, "tie_comparison")
    pred = collect("prediction")
    p = pred.merge(
        a[keys + ["overlap", "root", "incumbent_cross", "delay", "effect"]],
        on=keys,
        validate="one_to_one",
    )
    assert len(p) == len(a)
    p["margin"] = p.lag - p.detour
    p["pair_sign"] = np.sign(p.fav_i - p.fav_j)
    p["direction_ok"] = p.pair_sign == p.prefer_i
    p["active"] = p.changed > 0
    p["any_large"] = p.large > 0
    p["against"] = p.changed > p.win
    p["against_large"] = p.large > p.win20
    p["ambig"] = p.active & (p.pair_sign == 0)
    p["ordinary_ok"] = np.where(p.root == 2, p.fav_i, p.fav_j)
    p["pre_delay_high"] = (
        p.groupby(["state", "k"]).delay.rank(pct=True, method="average") > 0.75
    )
    rows = []
    for k, scope, block, q in blocks(p):
        selectors = {
            f: q.prediction == f
            for f in ["clear", "transit", "cheaper_bypass", "other_target", "no_bypass"]
        }
        selectors.update(
            all=q.k > 0,
            signaled=q.prefer_i != 0,
            overlap=q.overlap > 0,
            incumbent_cross=q.incumbent_cross > 0,
            high_delay=q.pre_delay_high,
            lag20=(q.lag >= 20),
            margin20=(q.prediction == "cheaper_bypass") & (q.margin >= 20),
        )
        for label, mask in selectors.items():
            x = q[mask]
            v = dict(
                k=k,
                scope=scope,
                block=block,
                label=label,
                pairs=len(x),
                active=x.active.sum(),
                large_pairs=x.any_large.sum(),
                votes=(x.direction_ok & x.active).sum(),
                tied_votes=x.ambig.sum(),
                exceptions=x.against.sum(),
                exceptions20=x.against_large.sum(),
            )
            v.update(
                x[
                    [
                        "n",
                        "changed",
                        "large",
                        "win",
                        "win20",
                        "completed20",
                        "win_complete20",
                        "ordinary_ok",
                    ]
                ]
                .sum()
                .to_dict()
            )
            rows.append(v)
    save(rows, "conditional")
    p[p.prefer_i != 0].to_csv(OUT / "direction_cases.csv", index=False)
    layouts = []
    for state in STATES:
        d = world(state)
        m = read(source(state) / f"menus/{state}.json.xz")
        free = sum(c in ".GS" for row in d["rows"] for c in row)
        z = groups[(groups.state == state) & (groups.tie == 0) & (groups.k == 8)]
        layouts.append(
            dict(
                state=state,
                layout=z.layout.iloc[0],
                agents=len(d["paths"]),
                free=free,
                density=len(d["paths"]) / free,
                delay=m["delay"],
                soc=m["soc"],
                rate=z.ge20.sum() / z.edges.sum(),
                incumbent=m["delay"] / m["soc"],
            )
        )
    save(layouts, "contexts")


if __name__ == "__main__":
    main()
