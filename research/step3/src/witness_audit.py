"""Order identities, swap effects and exact restart arithmetic on the discovery cases."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from math import comb

import numpy as np

from data import M1, M2, OUT, archive, read, table, witness


@lru_cache(None)
def orders(k):
    return np.array(list(permutations(range(k))), dtype=np.int16)


@lru_cache(None)
def ranks(k):
    return {tuple(o): i for i, o in enumerate(permutations(range(k)))}


@lru_cache(None)
def edges(k):
    r = ranks(k)
    uv = [
        (i, r[p[:j] + (p[j + 1], p[j]) + p[j + 2 :]], p[j], p[j + 1], j)
        for p, i in r.items()
        for j in range(k - 1)
        if p[j] < p[j + 1]
    ]
    return np.array(uv, np.int32).T.copy()


def unpack(x):
    ids = x["g"]
    lengths = np.array([len(p) - 1 for p in x["paths"]] + [0], int)
    refs = np.array(x["refs"], np.int32)
    if "seq" in x:
        refs = refs[np.asarray(x["seq"])]
    assert refs.shape == orders(len(ids)).shape
    costs = lengths[refs]
    full = (refs != -1).all(1)
    gain = np.where(full, np.maximum(x["old"] - costs.sum(1), 0), 0)
    return refs, costs, full, gain


def compare(x, z):
    assert x["g"] == z["g"] and x["old"] == z["old"]
    refs, costs, full, gain = unpack(x)
    k = len(x["g"])
    # Compare actual cell sequences, including all partial assignments.
    pool = {tuple(p): i for i, p in enumerate(x["paths"])}
    mapping = [pool.get(tuple(p), -2) for p in z["paths"]]
    index = ranks(k)
    for row in z["pp"]:
        j = index[tuple(row["order"])]
        assert gain[j] == row["gain"]
        for a, b in zip(row["ref"], refs[j]):
            if a != -1:
                assert mapping[a] == b
        if row["status"] == "ok":
            assert full[j] and costs[j].sum() == row["cost"]
        else:
            assert row["status"] == "over_incumbent_or_blocked" and gain[j] == 0
    return len(z["pp"])


def exact(hist, m, replace=True):
    # Return integer numerator, denominator of expected best gain.
    power = (lambda x: x**m) if replace else (lambda x: comb(x, m))
    total, num, prev = 0, 0, 0
    for g, c in sorted(hist.items()):
        total += int(c)
        cur = power(total)
        num += int(g) * (cur - prev)
        prev = cur
    return num, prev


def restart_rows(state, tie, hists, pbs, n):
    for replace in [True, False]:
        for m in range(
            1,
            n + 1 if replace else min(n, sum(next(iter(hists.values())).values())) + 1,
        ):
            ex = {i: exact(h, m, replace) for i, h in hists.items()}
            nums = {i: q[0] for i, q in ex.items()}
            den = next(iter(ex.values()))[1]
            best = max(nums.values())
            top = [i for i, v in nums.items() if v == best]
            j = min(top)
            yield dict(
                state=state,
                tie=tie,
                replacement=int(replace),
                starts=m,
                pick=j,
                tied_picks=" ".join(map(str, top)),
                expected=best / den,
                margin=(best - sorted(nums.values())[-2]) / den,
                pbs_if_original=pbs[j],
                loss_if_original=max(pbs.values()) - pbs[j],
            )


def rules(i, g, full, y):
    idx = np.argsort(orders(len(g)), axis=1)

    def pre(a, b):
        return idx[:, g.index(a)] < idx[:, g.index(b)]

    if i == 3:
        r = pre(4, 35) & pre(44, 7)
        return {"50+": (r, y >= 50), "51": (r & pre(44, 14), y == 51)}
    base = pre(26, 5) & pre(45, 58) & pre(56, 25)
    pos = base & (pre(26, 58) | pre(37, 58))
    high = pos & pre(37, 56)
    e = pre(26, 37) & (pre(5, 37) | pre(5, 58))
    model = np.where(pos, np.where(high, 61 + e, 4 + pre(26, 37) + e), 0)
    return {
        "complete": (base, full),
        "positive": (pos, y > 0),
        "61+": (high, y >= 61),
        "62": (high & e, y == 62),
        "gain": (model, y),
    }


def main():
    truth = []
    pair = []
    hist = []
    precedence = []
    restarts = []
    originals = {i: witness(i) for i in [3, 12]}
    orig2 = archive(M2, 4)
    for t in range(8):
        for state, xs, orig in [
            (M1, {i: read(OUT / f"g{i}-t{t}.json.xz") for i in originals}, originals),
            (
                M2,
                dict(enumerate(read(OUT / f"maze2-t{t}.json.xz"))),
                dict(enumerate(orig2)),
            ),
        ]:
            hists = {}
            for i, x in xs.items():
                if not t:
                    compare(x, orig[i])
                g = x["g"]
                k = len(g)
                meta = dict(state=state, k=k, group=i, tie=t)
                ref, c, ok, y = unpack(x)
                hists[i] = Counter(y)
                for raw, n in sorted(Counter((x["old"] - c.sum(1))[ok]).items()):
                    hist.append(dict(**meta, raw=raw, orders=n))
                hist.append(dict(**meta, raw="blocked", orders=int((~ok).sum())))
                if state == M2 and i not in (5, 6):
                    continue
                if state == M1:
                    for name, (est, obs) in rules(i, g, ok, y).items():
                        truth.append(
                            dict(
                                **meta,
                                rule=name,
                                predicted_sum=est.sum(),
                                observed_sum=obs.sum(),
                                mismatches=(est != obs).sum(),
                                under=(est < obs).sum(),
                                over=(est > obs).sum(),
                            )
                        )
                        if t == 0:
                            assert (est == obs).all()
                pos = np.argsort(orders(k), axis=1)
                for tag, good in [
                    ("full", ok),
                    ("positive", y > 0),
                    ("top", y == max(y)),
                    ("one_off", y >= max(y) - 1),
                ]:
                    necessary = [
                        (a, b)
                        for a, b in permutations(range(k), 2)
                        if np.all(pos[good, a] < pos[good, b])
                    ]
                    obey = np.ones(len(y), bool)
                    for a, b in necessary:
                        obey &= pos[:, a] < pos[:, b]
                    precedence.append(
                        dict(
                            **meta,
                            event=tag,
                            n=good.sum(),
                            allowed=obey.sum(),
                            extra=(obey & ~good).sum(),
                            all_pairs=" ".join(f"{g[a]}<{g[b]}" for a, b in necessary),
                        )
                    )
                u, v, a, b, _ = edges(k)
                d = y[u] - y[v]
                for j, left_index in combinations(range(k), 2):
                    mask = (a == j) & (b == left_index)
                    e = d[mask]
                    both = ok[u[mask]] & ok[v[mask]]
                    left = pos[:, j] < pos[:, left_index]
                    pair.append(
                        dict(
                            **meta,
                            a=g[j],
                            b=g[left_index],
                            pairs=len(e),
                            a_better=(e > 0).sum(),
                            b_better=(e < 0).sum(),
                            a_max=e.max(),
                            b_max=(-e).max(),
                            large=(abs(e) >= 20).sum(),
                            both_full_large=(both & (abs(e) >= 20)).sum(),
                            mean_adjacent=e.mean(),
                            mean_unmatched=y[left].mean() - y[~left].mean(),
                        )
                    )
            restarts += list(
                restart_rows(
                    state, t, hists, {i: z["pbs"]["gain"] for i, z in orig.items()}, 128
                )
            )
    for name, rows in [
        ("rule_tests", truth),
        ("witness_swaps", pair),
        ("raw_hist", hist),
        ("necessary_pairs", precedence),
        ("restart_sensitivity", restarts),
    ]:
        table(name, rows)


if __name__ == "__main__":
    main()
