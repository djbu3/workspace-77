"""Feasibility of all unique plans, including partial prefixes and ties."""

import json
import subprocess

import numpy as np

from data import EXTRA, OUT, STATES, WORK, read, source, table, world
from witness_audit import orders


def main():
    rows = []
    for s in STATES + EXTRA:
        d = world(s)
        z = read(source(s) / f"sipp/{s}.json.xz")
        audit = []
        meta = []
        for t in (0, 3):
            for x, ref in zip(read(OUT / f"panel/{s}-t{t}.json.xz"), z["groups"]):
                k = len(x["g"])
                seq = x.pop("seq")
                assert ref["g"] == x["g"] and ref["old"] == x["old"]
                assert set(seq) == set(range(len(x["refs"])))
                assert len(seq) == len(orders(k))
                assigned = np.asarray(x["refs"])[seq] != -1
                assert not (
                    np.diff(
                        np.take_along_axis(assigned, orders(k), axis=1).astype(np.int8),
                        axis=1,
                    )
                    > 0
                ).any()
                audit.append(dict(**x, paths_only=True))
                meta.append(
                    dict(state=s, k=k, tie=t, rows=len(seq), patterns=len(x["refs"]))
                )
        p = subprocess.run(
            [str(WORK / "bounds")],
            input=json.dumps(dict(**d, groups=audit, paths_only=True)),
            stdout=subprocess.PIPE,
            text=True,
            check=True,
        )
        for a, b in zip(meta, json.loads(p.stdout)["checks"], strict=True):
            rows.append(dict(**a, **b))
        print(s, flush=True)
    table("verified_plans", rows)


if __name__ == "__main__":
    main()
