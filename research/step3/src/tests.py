"""Small verifier regressions and end-to-end checks on archived data."""

import pandas as pd

from data import OUT, STATES
from reach import Grid
from witness_audit import exact, edges, orders


def check():
    # These verifier checks do not enter experimental denominators.
    g = Grid({"rows": ["...", "..."], "paths": [[0, 1], [2, 1, 0, 3]]})
    assert g.query(0, {}) == 1
    assert g.query(0, {1: [2, 1, 0, 3]}) == 3
    assert g.query(0, {1: [2, 2, 1, 0, 3]}, first_touch=True) == 1
    assert g.query(0, {1: [2, 2, 1, 0, 3]}) == 3
    assert (
        Grid({"rows": [".."], "paths": [[0, 1], [1, 0]]}).query(0, {1: [1, 0]}) is None
    )
    assert (
        Grid({"rows": ["..."], "paths": [[0, 1, 2], [2, 1]]}).query(0, {1: [2, 1]})
        is None
    )
    assert exact({0: 1, 2: 1}, 2) == (6, 4)
    assert exact({0: 1, 2: 1}, 2, False) == (2, 1)
    for k in [4, 8]:
        u, v, a, b, h = edges(k)
        assert len(set(zip(u, v))) == len(u) == len(orders(k)) * (k - 1) // 2
        assert ((orders(k)[u] != orders(k)[v]).sum(1) == 2).all()
        assert (orders(k)[u, h] == orders(k)[v, h + 1]).all()
        assert (orders(k)[u, h + 1] == orders(k)[v, h]).all()
        assert (a < b).all()

    def read(t):
        return pd.read_csv(OUT / (t + ".csv"))

    q = read("certificates")
    assert q.checked.sum() == len(q) == 1782 and (q.lb <= q.ub).all()
    z = read("states")
    assert len(z[z.state.isin(STATES)]) == 96
    p = read("menu_curve")
    assert p.query("state=='maze1-early' and k==8 and best==12").starts.min() == 42
    assert p.query("state=='maze2-early' and k==4 and best==5").starts.min() == 19
    a = read("critical_swaps")
    assert (
        len(a) == 588
        and (a.delta37 + a.delta25 + a.delta56 == a.before - a.after).all()
    )
    assert (a.ban_56_at107 == 123).all() and (a.only107 == 108).all()
    assert (a.remove107 == a.early).all()
    e = read("events").query("scope=='primary' and block=='all' and tie==0")
    assert e.edges.sum() == 911 * 141120 + 871 * 36
    assert (e[e.kind == "clear"].changed == 0).all()
    print("Verifier and published-table checks passed")


if __name__ == "__main__":
    check()
