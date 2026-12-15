"""Hold PP witnesses fixed while also varying PBS shortest-path ties."""

from collections import Counter

from data import M1, M2, OUT, archive, dump, read, replay, table, world
from integrity import key
from reach import Grid, combine
from witness_audit import exact, unpack


def main():
    sensitivity = []
    records = []
    for s, k in [(M1, 8), (M2, 4)]:
        d = world(s)
        grid = Grid(d)
        original = archive(s, k)
        ids = list(range(len(original)))
        for t in range(8):
            pp = (
                {i: read(OUT / f"g{i}-t{t}.json.xz") for i in [3, 12]}
                if s == M1
                else dict(enumerate(read(OUT / f"maze2-t{t}.json.xz")))
            )
            scores = {j: Counter(unpack(x)[-1]) for j, x in pp.items()}
            jobs = [dict(g=original[i]["g"], tie=t, pbs=True) for i in ids]
            res = replay(d, jobs)
            dump(OUT / f"pbs-{s}-t{t}.json.xz", res)
            for i, x in enumerate(res):
                assert x["cut"] == 0
                if x["status"] == "ok":
                    g = x["g"]
                    ps = [x["paths"][j] for j in x["ref"]]
                    h = max(map(len, grid.paths + ps))
                    occ = [[0] * (h + 1) for _ in range(5)]
                    for j, p in enumerate(grid.paths):
                        if j not in g:
                            occ = combine(occ, grid.mask(p, h))
                    for j, p in zip(g, ps, strict=True):
                        grid.valid(j, p)
                        z = grid.mask(p, h)
                        assert not any(a & b for a, b in zip(z[0], occ[0]))
                        for u, (a, b) in enumerate(zip(p, p[1:]), 1):
                            if a != b:
                                assert not occ[{1: 1, -1: 2, 32: 3, -32: 4}[b - a]][
                                    u
                                ] & (1 << b)
                        occ = combine(occ, z)
                    assert (
                        max(0, original[i]["old"] - sum(len(p) - 1 for p in ps))
                        == x["gain"]
                    )
                else:
                    assert x["gain"] == 0
                if t == 0:
                    assert x["gain"] == original[i]["pbs"]["gain"]
                records.append(
                    dict(
                        state=s,
                        tie=t,
                        idx=i,
                        pbs=x["gain"],
                        status=x["status"],
                        expanded=x["expanded"],
                    )
                )
            for m in [1, 8, 18, 19, 20, 21, 22, 32, 41, 42, 64, 68, 128]:
                v = {j: exact(h, m)[0] for j, h in scores.items()}
                best = max(v, key=lambda j: (v[j], key("tie", s, original[j]["g"])))
                hi = max(x["gain"] for x in res)
                sensitivity.append(
                    dict(
                        state=s,
                        tie=t,
                        starts=m,
                        scope="3 and 12" if s == M1 else "all",
                        source=best,
                        pbs=res[best]["gain"],
                        best_pbs=hi,
                        loss=hi - res[best]["gain"],
                    )
                )
    table("pbs_sensitivity", sensitivity)
    table("pbs_rerun", records)


if __name__ == "__main__":
    main()
