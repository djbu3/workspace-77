"""Individual robot accounting and targeted reservation interventions."""

from collections import Counter
from functools import lru_cache
from itertools import permutations

from data import M1, OUT, read, table, world
from reach import Grid, combine
from witness_audit import edges, orders, unpack


def waits(p):
    return sum(a == b for a, b in zip(p, p[1:]))


def divergence(p, q):
    return next(
        (
            t
            for t in range(max(len(p), len(q)))
            if p[min(t, len(p) - 1)] != q[min(t, len(q) - 1)]
        ),
        None,
    )


def main():
    x = read(OUT / "g12-t0.json.xz")
    grid = Grid(world(M1))
    g = x["g"]
    paths = x["paths"]
    outside = {i: p for i, p in enumerate(grid.paths) if i not in g}
    h = 1 + max(map(len, grid.paths + paths))
    base = [[0] * (h + 1) for _ in range(5)]
    for p in outside.values():
        base = combine(base, grid.mask(p, h))

    def inject(res, goal, t, once=False):
        clone = [res[0].copy(), *res[1:]]
        for u in range(t, t + 1 if once else h + 1):
            clone[0][u] |= 1 << goal
        return clone

    guards = []
    for traveler, owner in [(26, 5), (56, 25), (45, 58), (56, 37)]:
        root = x["refs"][
            next(t for t, o in enumerate(permutations(g)) if o[0] == owner)
        ]
        p = paths[root[g.index(owner)]]
        cell = p[-1]
        arrival = len(p) - 1

        def close(t):
            return grid.distance(traveler, inject(base, cell, t))

        lo, hi = -1, h
        assert close(hi) is not None
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if close(mid) is None:
                lo = mid
            else:
                hi = mid
        gates = dict(
            traveler=traveler,
            owner=owner,
            x=cell % grid.w,
            y=cell // grid.w,
            arrival=arrival,
            solo=grid.distance(traveler, base),
            with_owner=grid.query(traveler, {**outside, owner: p}),
            approach_only=grid.query(traveler, {**outside, owner: p}, vanish=[owner]),
            tail_only=close(arrival),
            earliest_permissible_tail=hi,
        )
        guards.append(gates)
    table("gates", guards)
    deadline = {
        r["traveler"]: (r["owner"], r["earliest_permissible_tail"]) for r in guards[:3]
    }
    u, v, a, b, depth = edges(8)
    idx = (a == g.index(37)) & (b == g.index(56))
    ref, c, ok, y = unpack(x)
    failures = Counter()
    for o, r in zip(permutations(g), ref):
        if -1 not in r:
            continue
        t = next(i for i in o if r[g.index(i)] < 0)
        owner, crit = deadline.get(t, (-1, 0))
        prior = r[g.index(owner)] if owner in g else -1
        tm = len(paths[prior]) - 1 if prior >= 0 else None
        failures[t, owner, tm, crit, tm is not None and tm < crit] += 1
    table(
        "blockers",
        [
            dict(robot=t, owner=z, park=tm, threshold=c0, sufficient=flag, n=n)
            for (t, z, tm, c0, flag), n in failures.items()
        ],
    )
    raw = read(OUT / "uncached.json.xz")
    fresh = {}

    @lru_cache(None)
    def check_astar(order_prefix, route):
        res = base
        for j in order_prefix:
            res = combine(res, grid.mask(raw["paths"][j], h))
        i, idx = route
        expected = grid.distance(i, res)
        if idx < 0:
            assert expected is None
        else:
            p = raw["paths"][idx]
            grid.valid(i, p)
            assert expected == len(p) - 1 and len(p) <= h
            for t in range(h + 1):
                z = p[min(t, len(p) - 1)]
                assert not (1 << z) & res[0][t]
                if 0 < t < len(p) and z != p[t - 1]:
                    j = {1: 1, -1: 2, 32: 3, -32: 4}[z - p[t - 1]]
                    assert not (1 << z) & res[j][t]

    for i, r, s in zip(raw["indices"], raw["astar"], raw["sipp"], strict=True):
        assert all(
            a0 >= 0 and raw["paths"][a0] == paths[b0] for a0, b0 in zip(s, ref[i])
        )
        prefix = []
        for j in orders(8)[i]:
            check_astar(tuple(sorted(prefix)), (g[j], r[j]))
            if r[j] < 0:
                break
            prefix.append(r[j])
        assert len(prefix) == sum(t >= 0 for t in r)
        L = [len(raw["paths"][t]) - 1 if t >= 0 else None for t in r]
        fresh[i] = (
            max(0, x["old"] - sum(L)) if None not in L else 0,
            L[g.index(37)],
            L[g.index(56)],
            next((g[j] for j in orders(8)[i] if r[j] < 0), None),
        )

    @lru_cache(None)
    def test(prefix, early, through):
        res = base
        for q in prefix:
            res = combine(res, grid.mask(paths[q], h))
        goal = grid.paths[37][-1]
        dt = grid.distance(37, res)
        assert len(paths[early]) - 1 == dt
        assert len(paths[through]) - 1 == grid.distance(56, res) == 122
        assert paths[through][107] == goal
        no107 = grid.distance(56, inject(res, goal, 107, True))
        parked = grid.distance(56, inject(res, goal, dt))
        lone = grid.distance(37, inject(res, goal, 107, True))
        late = combine(res, grid.mask(paths[through], h))
        removed = [late[0].copy(), *late[1:]]
        removed[0][107] &= ~(1 << goal)
        assert not res[0][107] & (1 << goal)
        released = grid.distance(37, removed)
        # A vertex-only relaxation may leave an edge reservation. It is
        # deliberately not a feasible fleet score.
        return dt, no107, parked, lone, released, grid.distance(37, late, True)

    counts = []
    transitions = []
    data = []
    for tie in range(8):
        alt = read(OUT / f"g12-t{tie}.json.xz")
        _, cost, valid, gain = unpack(alt)
        sel = gain[u[idx]] != gain[v[idx]]
        for (before, after), n in Counter(zip(gain[u[idx]], gain[v[idx]])).items():
            transitions.append(dict(tie=tie, before=before, after=after, n=n))
        m37 = cost[v[idx], g.index(37)] - cost[u[idx], g.index(37)]
        counts.append(
            dict(
                tie=tie,
                pairs=int(idx.sum()),
                changed=int(sel.sum()),
                large=int((abs(gain[u[idx]] - gain[v[idx]]) >= 20).sum()),
                local60=int(((m37 >= 60) & valid[u[idx]] & valid[v[idx]]).sum()),
            )
        )
    table("transitions", transitions)
    table("swap_ties", counts)
    for left_index, r, j in zip(u[idx], v[idx], depth[idx]):
        if y[left_index] == y[r]:
            continue
        assert ok[left_index] and ok[r]
        order = [g[i] for i in orders(8)[left_index]]
        prefix = tuple(sorted(int(ref[left_index, g.index(i)]) for i in order[:j]))
        early, through = ref[left_index, g.index(37)], ref[r, g.index(56)]
        dt, ban, park, only, removed, touch = test(prefix, early, through)
        row = dict(
            l=left_index,
            r=r,
            order=" ".join(map(str, order)),
            prefix=j,
            prior_refs=" ".join(map(str, prefix)),
            before=y[left_index],
            after=y[r],
            early=dt,
            ban_56_at107=ban,
            park37=park,
            only107=only,
            remove107=removed,
            earliest_touch=touch,
        )
        first = []
        for i, t in enumerate(g):
            p = paths[ref[left_index, i]]
            q = paths[ref[r, i]]
            row[f"delta{t}"] = len(q) - len(p)
            row[f"wait{t}"] = waits(q) - waits(p)
            row[f"div{t}"] = divergence(p, q)
            row[f"first_goal{t}"] = q.index(q[-1])
            if row[f"div{t}"] is not None:
                first.append((row[f"div{t}"], t))
        row["first_time"], row["first_agent"] = min(first)
        for name, ii in [("left", left_index), ("right", r)]:
            for field, val in zip(("gain", "cost37", "cost56", "fail"), fresh[ii]):
                row["astar_" + name + "_" + field] = val
        data.append(row)
    table("critical_swaps", data)
    print(
        "distinct local interventions",
        test.cache_info(),
        "fresh calls",
        check_astar.cache_info(),
    )


if __name__ == "__main__":
    main()
