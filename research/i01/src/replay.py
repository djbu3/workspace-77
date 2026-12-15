"""Replay selected archived groups, verify inputs and run negative verifier unit tests."""

from panel import *
from verify import Reservations
from unified import assess


def rejects(fun):
    try:
        fun()
    except (AssertionError, ValueError):
        return
    raise AssertionError("accepted an invalid mutation")


def test():
    assert __debug__
    examples = 0
    for name in DEV:
        s = name + "1-early"
        m, p, P = state_data(s)
        v = Reservations(P, p)
        z = read(R / f"sipp/{s}.json.xz")
        assert m["soc"] == z["soc"] == v.cost
        sample = [
            next(
                r for r in z["groups"] if len(r["g"]) == k and r["g"] == m["menus"][str(k)][1]["g"]
            )
            for k in [4, 8]
        ]
        jobs = [configs(s, r["g"], p, m["shortest"]) for r in sample]
        for r, q, j in zip(sample, execute(P, p, jobs), jobs):
            for key in ["pp", "pbs", "cbs", "old", "paths"]:
                assert r[key] == q[key], (s, key)
            for key in ["draws", "priority", "g", "low_limit", "pbs_limit", "cbs_limit"]:
                assert j[key] == r[key]
            assert j["draws"]["A"]["refs"] != j["draws"]["B"]["refs"] != j["draws"]["E"]["refs"]
            v.group(r)
            examples += 1
        rejects(lambda: P.verify([[]] + p[1:]))
        rejects(lambda: P.verify([p[0] + [p[0][-1]]] + p[1:]))
        rejects(lambda: P.verify([p[0][:1] + [-1] + p[0][1:]] + p[1:]))
    # Isolated verifier unit fixtures only. No optimization or measurements use them.
    b = object.__new__(Problem)
    b.w = 3
    b.n = 2
    b.free = set(range(6))
    b.start = [0, 2]
    b.goal = [1, 0]
    rejects(lambda: b.verify([[0, 1], [2, 2, 1, 0]]))  # later visit to a held goal
    rejects(lambda: b.verify([[0, 1], [2, 1, 0]]))  # same-time vertex
    b.start = [0, 1]
    rejects(lambda: b.verify([[0, 1], [1, 0]]))  # swap
    b.start = [0, 2]
    assert (
        b.verify([[0, 1, 4, 1], [2, 5, 2, 2, 5, 4, 3, 0]]) == 10
    )  # early goal, leaves and returns
    x = read(R / "unified/warehouse1-late.json.xz")
    for q in x["pbs"]:
        if "pbs_replan_cost: -1" in q["log"]:
            assert q["gain"] == 0 and q["feasible"] is None
    assert assess(None, None, [], "Improvement: 946\npbs_replan_cost: -1", "pbs")["gain"] == 0
    print("Passed", examples, "exact record replays and negative verifier checks.")


if __name__ == "__main__":
    test()
