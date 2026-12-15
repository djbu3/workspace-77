"""Checks outside the controlled PP panel, with native decision spaces intact."""

import re

from data import BASE, M1, STATES, read, table, world
from reach import Grid


def cost_step(z):
    return sum(len(p) - 1 for p in z)


def follow():
    out = []
    for index, state in enumerate(STATES + [M1] * 3):
        f = f"follow/{state}" if index < 48 else f"replicas/maze{index - 47}"
        r = read(BASE / (f + ".json.xz"))
        for branch, a in r["branches"].items():
            for method in ["adaptive", "fixed"]:
                if a["ids"][0] not in r["runs"]:
                    assert a["ids"][0] == a["ids"][1] and not a["immediate"]
                    out.append(
                        dict(
                            state=state,
                            source=f,
                            branch=branch,
                            method=method,
                            seed="same_state",
                            immediate=0,
                            after16=0,
                            after64=0,
                            after128=0,
                        )
                    )
                    continue
                p, q = [r["runs"][j][method] for j in a["ids"]]
                assert p["seed"] == q["seed"] and p["soc"] - q["soc"] == a["immediate"]
                assert all(
                    t["rc"] == 0
                    and len(t["progress"]) == 128
                    and t["progress"][-1] == t["cost"]
                    and sorted(t["progress"], reverse=True) == t["progress"]
                    for t in [p, q]
                )
                out.append(
                    dict(
                        state=state,
                        source=f,
                        branch=branch,
                        method=method,
                        seed=p["seed"],
                        immediate=a["immediate"],
                        after16=p["progress"][15] - q["progress"][15],
                        after64=p["progress"][63] - q["progress"][63],
                        after128=p["cost"] - q["cost"],
                    )
                )
    table("continuations", out)


def other():
    out = []
    for f in ["random", "empty"]:
        for i in range(1, 5):
            s = f"{f}{i}-early"
            r = read(BASE / f"learned/{s}.json.xz")
            x = r["svm"]
            y = r["nns"]
            pp = x["pp"]["results"]
            assert x["first"] == x["rank"][0]
            out.append(
                dict(
                    state=s,
                    svm_n=len(pp),
                    svm_first=pp[x["first"]]["gain"],
                    svm_retries=pp[x["accepted"]]["gain"]
                    if x["accepted"] is not None
                    else 0,
                    nns_size=len(y["original_mask"]["g"]),
                    nns=y["original_mask"]["gain"],
                    nns_strict=y["strict_mask"]["gain"],
                    slot=y["pick"],
                )
            )
    table("published", out)
    out = []
    for state in STATES[::2]:
        s = state.split("-")[0]
        orig = read(BASE / f"native/{state}.json.xz")
        for label in ["late", "roulette", "tackle", "uniform", "walk", "greedy"]:
            path = BASE / f"extended/{s}-{label}.json.xz"
            x = read(path if path.exists() else BASE / f"native/{s}-{label}.json.xz")
            assert x["ok"] and cost_step(x["paths"]) == x["soc"]
            out.append(
                dict(
                    case=s,
                    label=label,
                    initial=x["init_cost"],
                    same=int(x["init_cost"] == orig["soc"]),
                    cost=x["soc"],
                    gain=x["init_cost"] - x["soc"],
                    attempts=x["steps"],
                )
            )
    table("native_runs", out)


def external():
    out = []
    for state in STATES:
        for k in [4, 8]:
            path = BASE / f"challenge/{state}-{k}.json.xz"
            if not path.exists():
                continue
            d = world(state)
            grid = Grid(d)
            tests = read(path)["tests"]
            original = read(BASE / f"menus/{state}.json.xz")["menus"][str(k)]
            for i, x in enumerate(tests):
                g = x["g"]
                assert g == original[i]["g"]
                old = cost_step([grid.paths[j] for j in g])
                z = re.findall(r"pbs_replan_cost:\s*(-?\d+)", x["log"])
                cost = int(z[-1]) if z else -1
                valid = False
                if cost >= 0 and x["gain"] > 0:
                    assert x["rc"] == 0 and old - cost == x["gain"]
                    routes = {}
                    for line in x["log"].splitlines():
                        m = re.match(r"agent (\d+) ", line)
                        if not m:
                            continue
                        j = int(m[1])
                        xy = [
                            (int(a), int(b))
                            for a, b in re.findall(r"\((\d+),(\d+)\)", line)
                        ]
                        p = [a * grid.w + b for a, b in xy]
                        grid.valid(j, p)
                        routes[j] = p
                    assert sorted(routes) == g and cost_step(routes.values()) == cost
                    plan = [routes.get(j, p) for j, p in enumerate(grid.paths)]
                    # Full, padded plan including the unchanged complement.
                    for tick in range(max(map(len, plan))):
                        seen = set()
                        arcs = set()
                        for p in plan:
                            u = p[min(max(tick - 1, 0), len(p) - 1)]
                            v = p[min(tick, len(p) - 1)]
                            assert v not in seen and (v, u) not in arcs
                            seen.add(v)
                            arcs.add((u, v))
                    valid = True
                out.append(
                    dict(
                        state=state,
                        k=k,
                        idx=i,
                        gain=x["gain"],
                        old=old,
                        cost=cost,
                        positive_checked=valid,
                    )
                )
    table("independent_pbs", out)


if __name__ == "__main__":
    follow()
    other()
    external()
