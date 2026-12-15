"""Independent audit of the archives. No original Python modules are used."""

import hashlib
import json
import random
import subprocess
from itertools import permutations

from data import BASE, OUT, STATES, WORK, read, table, world


def key(*args):
    return int(hashlib.sha256("|".join(map(str, args)).encode()).hexdigest()[:7], 16)


def verify(x, old):
    g = x["g"]
    k = len(g)
    assert old == x["old"] and g == sorted(set(g))
    assert (
        x["low_limit"] == 200000
        and x["pbs_limit"] == 256
        and x["cbs_limit"] == (512 if k == 4 else 192)
    )
    p = x["pbs"]
    c = x["cbs"]
    assert (
        0 <= p["expanded"] <= 256
        and p["cut"] == 0
        and 0 <= c["expanded"] <= x["cbs_limit"]
    )
    assert p["status"] in ("ok", "order_tree_exhausted")
    if p["status"] != "ok":
        assert p["gain"] == 0 and not p["ref"] and p["expanded"] < 256
    assert c["status"] in ("optimal", "cbs_cap") and c["cost"] == c["ub"]
    assert (c["status"] == "optimal") == (c["lb"] == c["ub"])
    assert c["root_lb"] <= c["lb"] <= c["ub"] <= old
    assert x["exact"] == (old - c["ub"] if c["lb"] == c["ub"] else None)
    if x["exact"] is None:
        assert c["expanded"] == x["cbs_limit"]
    assert x["gain_bounds"] == [old - c["ub"], old - c["lb"]]
    refs = set()
    for r in x["pp"] + [p, c]:
        z = r["ref"]
        if not z:
            continue
        assert len(z) == k and min(z) >= -1 and max(z) < len(x["paths"])
        refs.add(tuple(z))
        if "order" in r:
            assert sorted(r["order"]) == list(range(k))
            assigned = [int(z[i] != -1) for i in r["order"]]
            assert assigned == sorted(assigned, reverse=True)
        if -1 in z:
            assert (
                r["status"] == "over_incumbent_or_blocked"
                and r["gain"] == 0
                and "cost" not in r
            )
        else:
            assert r["status"] in ("ok", "cbs_cap", "optimal")
            new = sum(len(x["paths"][j]) - 1 for j in z)
            assert (
                new == r["cost"] and r["gain"] == max(0, old - new) and new >= c["ub"]
            )
    return dict(
        paths=x["paths"], g=g, old=old, refs=sorted(refs), lb=c["lb"], root=c["root_lb"]
    )


def check_state(state, seeds):
    d = world(state)
    p = d["paths"]
    z = read(BASE / f"sipp/{state}.json.xz")
    n = read(BASE / f"native/{state}.json.xz")
    m = read(BASE / f"menus/{state}.json.xz")
    digest = hashlib.sha256(json.dumps(p, separators=(",", ":")).encode()).hexdigest()
    assert (
        digest == m["path_hash"] == z["path_hash"] and m["state"] == state == z["state"]
    )
    assert (
        m["soc"] == z["soc"] == sum(len(u) - 1 for u in p) and n["ok"] and n["rc"] == 0
    )
    assert "--seed=" + str(n["seed"]) in n["args"] and "--initAlgo=PP" in n["args"]
    lengths = m["shortest"]
    rows = []
    jobs = []
    groups = z["groups"]
    j = 0
    for k in [4, 8]:
        items = m["menus"][str(k)]
        assert len(items) == len({tuple(b["g"]) for b in items})
        for idx, item in enumerate(items):
            x = groups[j]
            j += 1
            g = item["g"]
            assert g == x["g"] and len(g) == k
            assert all(0 <= i < len(p) for i in g)
            pp = x["pp"]
            orders = [r["order"] for r in pp]
            if k == 4:
                assert sorted(tuple(o) for o in orders) == list(permutations(range(k)))
            used = set()
            for split in "ABE":
                batch = x["draws"][split]
                seed = key("pp", state, g, split)
                assert seed == batch["seed"]
                seeds[seed].append((state, idx, k, split))
                rng = random.Random(seed)
                assert len(batch["refs"]) == 8
                for q in batch["refs"]:
                    assert len(q) == 8
                    for i in q:
                        assert orders[i] == rng.sample(range(k), k)
                        used.add(i)
            for strategy, fn in dict(
                id=lambda a: a,
                long=lambda a: -lengths[g[a]],
                short=lambda a: lengths[g[a]],
                delay=lambda a: lengths[g[a]] + 1 - len(p[g[a]]),
            ).items():
                i = x["priority"][strategy]
                assert orders[i] == sorted(range(k), key=fn)
                used.add(i)
            assert k == 4 or used == set(range(len(pp)))
            jobs.append(verify(x, sum(len(p[a]) - 1 for a in g)))
            rows.append(
                dict(
                    state=state,
                    stage=n["label"],
                    seed=n["seed"],
                    steps=n["steps"],
                    soc=m["soc"],
                    k=k,
                    idx=idx,
                    n_pp=len(pp),
                    cutoff=sum(r["status"] != "ok" for r in pp),
                    pbs=x["pbs"]["status"],
                    cbs=x["cbs"]["status"],
                    lb=x["cbs"]["lb"],
                    ub=x["cbs"]["ub"],
                )
            )
    assert j == len(groups)
    r = subprocess.run(
        [str(WORK / "bounds")],
        input=json.dumps(dict(**d, groups=jobs)),
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    check = json.loads(r.stdout)
    assert check["shortest"] == lengths
    for a, b in zip(rows, check["checks"], strict=True):
        a.update(b)
    return rows


if __name__ == "__main__":
    from collections import defaultdict

    rows = []
    seeds = defaultdict(list)
    for state in STATES:
        rows += check_state(state, seeds)
        print(state, len(rows), sum(1 - r["checked"] for r in rows), flush=True)
    table("certificates", rows)
    (OUT / "seeds.json").write_text(
        json.dumps(
            dict(
                total=sum(map(len, seeds.values())),
                unique=len(seeds),
                repeats={k: v for k, v in seeds.items() if len(v) > 1},
            ),
            indent=2,
        )
        + "\n"
    )
