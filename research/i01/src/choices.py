"""Decision rules use only A or B. E is reserved for evaluation."""

from common import *
from statistics import mean


def select(state, items, values):
    return max(range(len(values)), key=lambda i: (values[i], seed("tie", state, items[i]["g"])))


def replicate(d, split, restarts=8):
    return [
        max(block[:restarts], key=lambda i: d["pp"][i]["gain"])
        for block in d["draws"][split]["refs"]
    ]


def value(d, split, restarts=8):
    return mean(d["pp"][i]["gain"] for i in replicate(d, split, restarts))


def values(items, split, r=8):
    return [value(d, split, r) for d in items]


def best_pair(state, items):
    return select(state, items, values(items, "A")), select(
        state, items, [d["pbs"]["gain"] for d in items]
    )


def outcome(p, d, how):
    r = d["pbs"] if how == "pbs" else d["pp"][replicate(d, "E")[0]]
    q = p.copy()
    if r["gain"] > 0:
        for i, ref in zip(d["g"], r["ref"]):
            q[i] = d["paths"][ref]
    return q
