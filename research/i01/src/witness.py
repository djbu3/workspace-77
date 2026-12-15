"""Post-hoc stress test of the first maze reversal. No contribution to prevalence estimates."""

from panel import *
from verify import Reservations
from choices import *
from collections import Counter


def witness():
    f = "maze1-early.json.xz"
    state = "maze1-early"
    m, p, P = state_data(state)
    items = [d for d in read(R / "sipp" / f)["groups"] if len(d["g"]) == 8]
    for j in best_pair(state, items):
        dest = R / "witness" / f"group{j}.json.xz"
        if dest.exists():
            continue
        d = items[j]
        job = configs(state, d["g"], p, m["shortest"])
        job["orders"] = list(itertools.permutations(range(8)))
        job["cbs_limit"] = 4096
        z = execute(P, p, [job])[0]
        z.update(
            g=d["g"],
            gain_bounds=[d["old"] - z["cbs"]["ub"], d["old"] - z["cbs"]["lb"]],
            exact=d["old"] - z["cbs"]["ub"] if z["cbs"]["status"] == "optimal" else None,
        )
        assert len(z["pp"]) == 40320 and z["pbs"]["gain"] == d["pbs"]["gain"]
        lookup = {tuple(a["order"]): a["gain"] for a in z["pp"]}
        assert len(lookup) == 40320 and all(lookup[tuple(a["order"])] == a["gain"] for a in d["pp"])
        Reservations(P, p).group(z)
        hist = Counter(lookup.values())
        expectations = {}
        for r in [1, 2, 4, 8, 16, 32, 64, 128, 256]:
            a = 0
            ex = 0
            for gain, n in sorted(hist.items()):
                ex += gain * (((a + n) / 40320) ** r - (a / 40320) ** r)
                a += n
            expectations[r] = ex
        z.update(
            state=state,
            index=j,
            cbs_limit=4096,
            pbs_limit=256,
            low_limit=200000,
            hist=dict(hist),
            expected=expectations,
        )
        dump(dest, z)
        print(j, z["gain_bounds"], len(hist), expectations, flush=True)


if __name__ == "__main__":
    witness()
