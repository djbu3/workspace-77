"""Verify full and partial proposals using a separate Python collision implementation."""

from panel import state_data
from common import *
from collections import Counter
import sys


class Reservations:
    def __init__(self, P, paths):
        self.P = P
        self.paths = paths
        self.cost = P.verify(paths)
        self.h = max(map(len, paths))
        self.occ = [{p[min(t, len(p) - 1)]: i for i, p in enumerate(paths)} for t in range(self.h)]
        self.visits = {}
        for i, p in enumerate(paths):
            for t, x in enumerate(p):
                self.visits.setdefault(x, []).append((i, t))

    def route(self, i, p, g):
        self.P.route(i, p)
        for t, b in enumerate(p):
            current = self.occ[min(t, self.h - 1)]
            j = current.get(b)
            assert j is None or j in g, ("vertex", i, j, t)
            if t:
                a = p[t - 1]
                j = current.get(a)
                assert j is None or j in g or self.occ[min(t - 1, self.h - 1)].get(b) != j, (
                    "swap",
                    i,
                    j,
                    t,
                )
        assert not any(t >= len(p) and j not in g for j, t in self.visits[p[-1]]), ("future", i)

    def group(self, d):
        ids = d["g"]
        pool = d["paths"]
        old = sum(len(self.paths[i]) - 1 for i in ids)
        assert old == d["old"]
        checked = set()
        pairs = set()
        free = set(ids)
        for x in d["pp"] + [d["pbs"], d["cbs"]]:
            ref = x["ref"]
            assert not ref or len(ref) == len(ids)
            present = []
            for i, r in zip(ids, ref):
                if r < 0:
                    continue
                if (i, r) not in checked:
                    self.route(i, pool[r], free)
                    checked.add((i, r))
                for j in present:
                    if (j, r) in pairs:
                        continue
                    p, q = pool[j], pool[r]
                    a, b = p[0], q[0]
                    for t in range(1, max(len(p), len(q))):
                        u = p[t] if t < len(p) else p[-1]
                        v = q[t] if t < len(q) else q[-1]
                        assert u != v and (a, b) != (v, u)
                        a, b = u, v
                    pairs.add((j, r))
                present.append(r)
            if "cost" in x:
                assert len(present) == len(ids)
                cost = sum(len(pool[j]) - 1 for j in present)
                assert cost == x["cost"] and max(old - cost, 0) == x["gain"]
            else:
                assert x["gain"] == 0 and len(present) < len(ids)
        c = d["cbs"]
        assert c["cost"] == c["ub"] <= old and c["lb"] <= c["ub"]
        assert all(x["gain"] <= old - c["ub"] for x in d["pp"] + [d["pbs"]])
        if c["status"] == "optimal":
            assert c["lb"] == c["ub"] and d["exact"] == old - c["lb"]
        else:
            assert d["exact"] is None
        assert d["gain_bounds"] == [old - c["ub"], old - c["lb"]]
        return len(checked)


def audit(file):
    data = read(file)
    m, p, P = state_data(data["state"])
    v = Reservations(P, p)
    assert v.cost == m["soc"] == data["soc"] and data["path_hash"] == m["path_hash"]
    totals = Counter(states=1)
    assert [x["g"] for x in data["groups"]] == [x["g"] for k in ["4", "8"] for x in m["menus"][k]]
    for d in data["groups"]:
        totals["routes"] += v.group(d)
        totals["groups"] += 1
        for r in d["pp"]:
            totals["pp_" + r["status"]] += 1
            assert sorted(r["order"]) == list(range(len(d["g"])))
        for s in ["pbs", "cbs"]:
            totals[s + "_" + d[s]["status"]] += 1
        for part in d["draws"].values():
            assert len(part["refs"]) == 8 and all(len(z) == 8 for z in part["refs"])
            assert all(0 <= j < len(d["pp"]) for a in part["refs"] for j in a)
        if len(d["g"]) == 4:
            assert len({tuple(r["order"]) for r in d["pp"]}) == 24
    return totals


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    for name in sys.argv[1:] or ["panels", "cross"]:
        rows = {f.name.split(".")[0]: audit(f) for f in sorted((R / name).glob("*.xz"))}
        print(name, sum(rows.values(), Counter()), flush=True)
        dump(R / ("verified_" + name + ".json"), rows)
