"""Predicting a later swap from the empty prefix, never using its later suffix."""

import sys
from functools import lru_cache

import numpy as np

from data import EXTRA, OUT, STATES, read, table
from landscape import conflict, indices
from witness_audit import edges, unpack


def run(state):
    out = []
    for x in read(OUT / f"panel/{state}-t0.json.xz"):
        ids = x["g"]
        k = len(ids)
        u, v, a, b, h = edges(k)
        r, c, ok, y = unpack(x)
        pairs, pid, pos = indices(k)
        ii = first_two(k)
        rows = []
        for j, (p, q) in enumerate(pairs):
            ix = ii[j]
            left_index = u[ix]
            t = v[ix]
            A = x["paths"][r[left_index, p]]
            B = x["paths"][r[t, q]]
            kind = conflict(A, B)
            lag = 0
            detour = -1
            expected = 0
            if abs(kind) == 2:
                owner, traveler = (p, q) if kind == 2 else (q, p)
                first, last = (left_index, t) if kind == 2 else (t, left_index)
                crossing = x["paths"][r[last, traveler]]
                goal = x["paths"][r[first, owner]][-1]
                lag = (
                    max(i for i, z in enumerate(crossing) if z == goal)
                    + 1
                    - c[first, owner]
                )
                assert lag > 0
                if r[first, traveler] < 0:
                    label = "no_bypass"
                    expected = -1
                else:
                    detour = c[first, traveler] - c[last, traveler]
                    assert detour >= 0
                    if detour < lag:
                        label = "cheaper_bypass"
                        expected = 1
                    else:
                        label = "other_target"
                expected *= 1 if kind == 2 else -1
            else:
                label = "transit" if kind else "clear"
            rows.append(
                dict(
                    state=state,
                    k=k,
                    idx=sum(row["k"] == k for row in out) // len(pairs),
                    i=ids[p],
                    j=ids[q],
                    prediction=label,
                    lag=lag,
                    detour=detour,
                    prefer_i=expected,
                )
            )
        diff = y[u] - y[v]
        pred = np.array([q["prefer_i"] for q in rows])[pid]
        later = h != 0
        both = ok[u] & ok[v]
        for nm, flag in dict(
            n=later,
            changed=diff != 0,
            large=abs(diff) >= 20,
            win=pred * diff > 0,
            win20=pred * diff >= 20,
            completed20=both & (abs(diff) >= 20),
            win_complete20=both & (pred * diff >= 20),
            fav_i=diff > 0,
            fav_j=diff < 0,
        ).items():
            for row, n in zip(
                rows, np.bincount(pid[later & flag], minlength=len(pairs))
            ):
                row[nm] = n
        out.extend(rows)
    table("detail/" + state + "-prediction", out)
    print(state, flush=True)


@lru_cache(None)
def first_two(k):
    u, v, a, b, h = edges(k)
    pairs, pid, pos = indices(k)
    return np.flatnonzero(h == 0)[np.unique(pid[h == 0], return_index=True)[1]]


if __name__ == "__main__":
    for state in sys.argv[1:] or (STATES + EXTRA):
        run(state)
