"""Distribution tables and explicit prior-information controls for the swap probe."""

import numpy as np
import pandas as pd

from data import BASE, M1, M2, OUT, read, table, world
from summarize import collect
from witness_audit import exact


def main():
    h = pd.read_csv(OUT / "raw_hist.csv")
    h["gain"] = (
        pd.to_numeric(h.raw, errors="coerce").fillna(0).clip(lower=0).astype(int)
    )
    pm = h.groupby(["state", "k", "tie", "group", "gain"], as_index=False).orders.sum()
    pm["probability"] = pm.orders / pm.groupby(
        ["state", "k", "tie", "group"]
    ).orders.transform("sum")
    pm.to_csv(OUT / "probability.csv", index=False)
    curves = []
    for (state, k, t, g), a in pm.groupby(["state", "k", "tie", "group"]):
        hist = dict(zip(a.gain, a.orders))
        for m in range(1, 129):
            n, d = exact(hist, m)
            curves.append(dict(state=state, k=k, tie=t, group=g, starts=m, mean=n / d))
    table("expectations", curves)
    p = collect("prediction")
    p = p[p.scope == "primary"].copy()
    rows = []
    for s, x in p.groupby("state"):
        d = world(s)
        dist = read(BASE / f"menus/{s}.json.xz")["shortest"]
        P = d["paths"]
        for r in x.itertuples():
            i = r.i
            j = r.j

            def late(i, j):
                return max(
                    [t + 1 - dist[i] for t, y in enumerate(P[j]) if y == P[i][-1]] + [0]
                )

            dx = dist[i] - dist[j]
            dy = len(P[i]) - len(P[j])
            owner = late(i, j) - late(j, i)
            # Signs express which ID goes first. Ties abstain.
            rows.append(
                dict(
                    index=r.Index,
                    longer=np.sign(dx),
                    shorter=-np.sign(dx),
                    delay=np.sign(dy - dx),
                    incumbent=np.sign(owner),
                    solo_owner=(
                        int(r.prefer_i)
                        if r.prediction == "cheaper_bypass"
                        else -int(r.prefer_i)
                        if r.prediction == "no_bypass"
                        else 0
                    ),
                )
            )
    p = p.join(pd.DataFrame(rows).set_index("index"))
    y = []
    for k, x in p.groupby("k"):
        for region, b in [("all", x), ("probe", x[x.prefer_i != 0])]:
            for name in [
                "longer",
                "shorter",
                "delay",
                "incumbent",
                "solo_owner",
                "prefer_i",
            ]:
                q = b[b[name] != 0]
                sign = np.sign(q.fav_i - q.fav_j)
                y.append(
                    dict(
                        k=k,
                        sample=region,
                        rule=name,
                        pairs=len(q),
                        covered_edges=sum(q.n),
                        affected_pairs=sum(q.changed > 0),
                        vote_correct=sum(sign == q[name]),
                        vote_tie=sum((q.changed > 0) & (sign == 0)),
                        changed=sum(q.changed),
                        correct=sum(np.where(q[name] > 0, q.fav_i, q.fav_j)),
                    )
                )
    table("prior_controls", y)
    cases = []
    from witness_audit import ranks, unpack

    examples = [
        ("warehouse1-early", 9, [35, 185, 4, 11, 52, 107, 200, 227], 0),
        ("warehouse1-early", 9, [4, 11, 35, 185, 52, 107, 200, 227], 2),
        (M2, 15, [15, 23, 34, 14, 54, 40, 25, 51], 3),
        (M1, 12, [45, 26, 58, 5, 37, 50, 56, 25], 1),
    ]
    for s, i, o, j in examples:
        x = [z for z in read(OUT / f"panel/{s}-t0.json.xz") if len(z["g"]) == 8][i]
        g = x["g"]
        r, c, ok, y = unpack(x)
        for t in [o, o[:j] + [o[j + 1], o[j]] + o[j + 2 :]]:
            idx = ranks(8)[tuple(g.index(a) for a in t)]
            cases.append(
                dict(
                    state=s,
                    idx=i,
                    order=" ".join(map(str, t)),
                    rank=idx,
                    complete=ok[idx],
                    gain=y[idx],
                    raw=x["old"] - c[idx].sum() if ok[idx] else "",
                    lengths_by_id=" ".join(
                        f"{a}={v if b >= 0 else 'missing'}"
                        for a, v, b in zip(g, c[idx], r[idx])
                    ),
                )
            )
    table("adverse_examples", cases)


if __name__ == "__main__":
    main()
