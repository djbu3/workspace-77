"""Check the CBS root costs by independent simultaneous time-layer BFS with bit sets."""

from panel import *
from collections import Counter


def singles(P, p, g):
    # New reservations for each queried set. Bit x denotes reachability of cell x.
    H = max(len(p[i]) for i in g)
    outside = [r for i, r in enumerate(p) if i not in g]
    free = sum(1 << x for x in P.free)
    mask = {
        d: sum(1 << x for x in P.free if x + d in P.free and P.adjacent(x, x + d) == 1)
        for d in [-P.w, -1, 1, P.w]
    }
    alive = {i: 1 << P.start[i] for i in g}
    ends = {i: 1 << P.goal[i] for i in g}
    last = {
        i: max((t for r in outside for t, x in enumerate(r) if x == P.goal[i]), default=-1)
        for i in g
    }
    ans = {}
    for t in range(H):
        if t:
            occ = 0
            move = mask.copy()
            for r in outside:
                x = r[min(t, len(r) - 1)]
                occ |= 1 << x
                if t < len(r) and x != r[t - 1]:
                    move[r[t - 1] - x] &= ~(1 << x)
            for i, v in alive.items():
                a = v
                for d, b in move.items():
                    a |= ((v & b) << d) if d > 0 else ((v & b) >> -d)
                alive[i] = a & free & ~occ
        for i in list(alive):
            if t > last[i] and alive[i] & ends[i]:
                ans[i] = t
                del alive[i]
        if not alive:
            break
    assert not alive
    return [ans[i] for i in g]


if __name__ == "__main__":
    for file in sorted((R / "sipp").glob("*1-*.xz")):
        out = R / "bfs" / file.name
        if out.exists():
            continue
        z = read(file)
        m, p, P = state_data(z["state"])
        checks = []
        for x, y in zip(z["groups"], m["menus"]["4"] + m["menus"]["8"]):
            if not any(o in ["random0", "RandomWalk0", "top"] for o in y["origin"]):
                continue
            mins = singles(P, p, x["g"])
            assert sum(mins) == x["cbs"]["root_lb"], (z["state"], x["g"], mins, x["cbs"])
            checks.append(
                dict(
                    g=x["g"],
                    origin=y["origin"],
                    single_costs=mins,
                    root=sum(mins),
                    optimal=sum(mins) == x["cbs"]["ub"],
                )
            )
        print(z["state"], len(checks), flush=True)
        dump(out, checks)
