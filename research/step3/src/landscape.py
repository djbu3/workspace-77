"""Adjacent swaps, concentrations and exact precedence checks, by group and pair."""

import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations

import numpy as np

from data import EXTRA, OUT, STATES, read, source, table, world
from witness_audit import compare, edges, orders, unpack


@lru_cache(None)
def indices(k):
    u, v, a, b, h = edges(k)
    pairs = list(combinations(range(k), 2))
    ids = np.array([i * k + j for i, j in pairs])
    mapping = np.zeros(k * k, int)
    mapping[ids] = np.arange(len(pairs))
    return pairs, mapping[a * k + b], np.argsort(orders(k), axis=1).T.copy()


def poset(pos, ok):
    # The intersection of all successful linear orders gives the strongest
    # possible conjunction. Count its linear extensions by testing every order.
    if not np.any(ok) or np.all(ok):
        return (-1, 0)
    p = pos[:, ok]
    req = np.array([[np.all(a < b) for b in p] for a in p])
    cover = req & ~(req @ req)
    js, ls = np.where(cover)
    pred = np.ones(len(ok), bool)
    for j, second in zip(js, ls):
        pred &= pos[j] < pos[second]
    return (len(js), int((pred & ~ok).sum()))


def conflict(a, b):
    # code +/-2 means a/b is the early final arriver whose goal the other uses.
    # With distinct destinations, at most one is possible.
    if a[-1] in b[len(a) - 1 :]:
        return 2
    if b[-1] in a[len(b) - 1 :]:
        return -2
    for t in range(1, min(len(a), len(b))):
        if a[t] == b[t] or (a[t] == b[t - 1] and a[t - 1] == b[t]):
            return 1
    return 0


def classify(paths, refs, u, v, a, b):
    first = refs[u, a]
    second = refs[v, b]
    n = len(paths) + 1
    codes = (first + 1) * n + (second + 1)
    lookup = np.full(n * n, -3, np.int8)
    for q in np.flatnonzero(np.bincount(codes)):
        j, second = divmod(int(q), n)
        if j * second:
            lookup[q] = conflict(paths[j - 1], paths[second - 1])
    return lookup[codes]


def cohort(info, x, d, m, stats, by_pair, types):
    g = x["g"]
    k = len(g)
    pool = x["paths"]
    parent = d["paths"]
    pairs, pid, pos = indices(k)
    n = len(pairs)
    ref, c, ok, y = unpack(x)
    u, v, a, b, h = edges(k)
    delta = y[u] - y[v]
    z = abs(delta)
    big = z >= 20
    raw = x["old"] - c.sum(1)
    both = ok[u] & ok[v]
    one = ok[u] ^ ok[v]
    status = classify(pool, ref, u, v, a, b)
    cd = (c[v, a] - c[u, a]) + (c[v, b] - c[u, b])
    # Distinguish terminal crossing, any conflict and unplannable first path.
    post = (ref[v, a] != -1) & (ref[u, b] != -1)
    owner = np.where(status == 2, 1, -1)
    direct = owner * cd
    f = np.where(status == 2, ref[u, b], ref[v, a]) < 0
    for kind, mask in [
        ("blocked_pre", status == -3),
        ("clear", status == 0),
        ("transit", status == 1),
        ("target", abs(status) == 2),
    ]:
        tag = kind == "target"
        types.append(
            dict(
                **info,
                kind=kind,
                edges=int(mask.sum()),
                changed=int((mask & (z > 0)).sum()),
                large=int((mask & big).sum()),
                one_full_large=int((mask & big & one).sum()),
                both_full_large=int((mask & big & both).sum()),
                raw_large=int((mask & both & (abs(raw[u] - raw[v]) >= 20)).sum()),
                mass=int(z[mask].sum()),
                equal_pair_large=int((mask & big & both & (cd == 0)).sum()),
                same_prefix_possible=int((mask & post).sum()),
                owner_large=int((mask & big & (owner * delta > 0)).sum()) if tag else 0,
                owner_blocks=int((mask & f).sum()) if tag else 0,
                blocked_large=int((mask & f & big).sum()) if tag else 0,
                owner_despite_block=int((mask & f & big & (owner * delta > 0)).sum())
                if tag
                else 0,
                direct20=int((mask & post & big & (direct >= 20)).sum()) if tag else 0,
                owner_direct20=int(
                    (mask & post & big & (direct >= 20) & (owner * delta > 0)).sum()
                )
                if tag
                else 0,
            )
        )

    def agg(w):
        return np.bincount(pid, weights=w, minlength=n).astype(np.int64)

    mass = agg(z)
    n1 = agg(z > 0)
    n2 = agg(z > 1)
    n20 = agg(big)
    flips = (agg(delta > 0) > 0) & (agg(delta < 0) > 0)
    maxima = np.zeros(n, int)
    np.maximum.at(maxima, pid, z)
    parent_delay = [len(parent[i]) - 1 - m["shortest"][i] for i in g]
    roots = [
        pool[ref[j, i]]
        for i, j in enumerate(orders(k)[:, 0].tolist().index(r) for r in range(k))
    ]
    root_type = np.array([conflict(roots[j], roots[second]) for j, second in pairs])
    n_goal = agg(abs(status) == 2)
    right = agg((abs(status) == 2) & big & (owner * delta > 0))
    plus = agg(delta > 0)
    minus = agg(delta < 0)
    for idx, (j, second) in enumerate(pairs):
        i, t = g[j], g[second]
        p, q = parent[i], parent[t]
        cross = max(
            [r - m["shortest"][i] + 1 for r, x0 in enumerate(q) if x0 == p[-1]]
            + [r - m["shortest"][t] + 1 for r, x0 in enumerate(p) if x0 == q[-1]]
            + [0]
        )
        by_pair.append(
            dict(
                **info,
                i=i,
                j=t,
                delay=parent_delay[j] + parent_delay[second],
                overlap=len(set(p) & set(q)),
                incumbent_cross=cross,
                root=int(root_type[idx]),
                target_edges=n_goal[idx],
                owner_large=right[idx],
                effect=n1[idx],
                material=n2[idx],
                large=n20[idx],
                max=maxima[idx],
                mass=mass[idx],
                left=plus[idx],
                right=minus[idx],
            )
        )
    freq = np.bincount(y)
    r1, p1 = poset(pos, y > 0)
    r2, p2 = poset(pos, y == y.max())
    stats.append(
        dict(
            **info,
            g=" ".join(map(str, g)),
            orders=len(y),
            completed=ok.sum(),
            positive=(y > 0).sum(),
            peak=y.max(),
            floor=y.min(),
            modesize=freq.max(),
            nvalues=len(freq.nonzero()[0]),
            pairs=n,
            pairs_any=(n1 > 0).sum(),
            pairs_material=(n2 > 0).sum(),
            pairs_large=(n20 > 0).sum(),
            flips=flips.sum(),
            maxmass=mass.max(),
            totalmass=mass.sum(),
            edges=len(u),
            changed=n1.sum(),
            ge2=n2.sum(),
            ge5=(z >= 5).sum(),
            ge10=(z >= 10).sum(),
            ge20=big.sum(),
            ge50=(z >= 50).sum(),
            maxswap=z.max(),
            both_full=(both & big).sum(),
            conditional=(both & big & (cd == 0)).sum(),
            raw_hidden=(both & (abs(raw[u] - raw[v]) >= 20) & (z == 0)).sum(),
            pos_rules=r1,
            pos_extra=p1,
            top_rules=r2,
            top_extra=p2,
            delay=sum(parent_delay),
        )
    )


def run(state):
    d = world(state)
    m = read(source(state) / f"menus/{state}.json.xz")
    old = read(source(state) / f"sipp/{state}.json.xz")["groups"]
    stats = []
    pairs = []
    types = []
    paths = OUT / "panel"
    for t in (0, 3):
        data = read(paths / f"{state}-t{t}.json.xz")
        count = Counter()
        for j, x in enumerate(data):
            k = len(x["g"])
            idx = count[k]
            count[k] += 1
            assert old[j]["g"] == x["g"] == m["menus"][str(k)][idx]["g"]
            if t == 0:
                compare(x, old[j])
            info = dict(state=state, k=k, tie=t, idx=idx)
            cohort(info, x, d, m, stats, pairs, types)
    for name, rs in [("groups", stats), ("pairs", pairs), ("events", types)]:
        table("detail/" + state + "-" + name, rs)
    print(state, len(stats), flush=True)


if __name__ == "__main__":
    (OUT / "detail").mkdir(exist_ok=True)
    for s in sys.argv[1:] or (STATES + EXTRA):
        run(s)
