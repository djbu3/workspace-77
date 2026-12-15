"""All 588 damaging 37/56 swaps in reversed evaluation order."""

import json
import subprocess

from data import M1, OUT, WORK, dump, read, world
from witness_audit import edges, orders, unpack


def fresh():
    x = read(OUT / "g12-t0.json.xz")
    g = x["g"]
    u, v, a, b, _ = edges(8)
    *_, y = unpack(x)
    select = (a == g.index(37)) & (b == g.index(56)) & (y[u] != y[v])
    idx = [
        int(i) for left_index, r in zip(u[select], v[select]) for i in (left_index, r)
    ][::-1]
    assert len(idx) == 1176
    inp = dict(**world(M1), g=g, orders=orders(8)[idx].tolist())
    z = subprocess.run(
        [str(WORK / "uncached")],
        input=json.dumps(inp),
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    dump(OUT / "uncached.json.xz", dict(indices=idx, **json.loads(z.stdout)))


if __name__ == "__main__":
    fresh()
