"""Independent counterexample search for CBS bounds with OR-Tools time-expanded Boolean flow."""

from panel import *
from ortools.sat.python import cp_model
from collections import defaultdict, Counter


def check_bound(P, p, ids, bound, lengths):
    # Is there a completion one unit below the reported cost lower bound?
    target = bound - 1
    slack = target - sum(lengths[i] for i in ids)
    if slack < 0:
        return {"proof": "static", "target": target}
    deadline = {i: lengths[i] + slack for i in ids}
    T = max(deadline.values())
    if T > 460:
        return {"proof": "horizon_guard", "target": target}
    fixed = [r for i, r in enumerate(p) if i not in ids]
    occ = [{r[min(t, len(r) - 1)] for r in fixed} for t in range(T + 1)]
    swaps = [set()] + [{(r[t], r[t - 1]) for r in fixed if t < len(r)} for t in range(1, T + 1)]
    if any(P.goal[i] in r[T + 1 :] for r in fixed for i in ids):
        return {"proof": "late_block", "target": target}
    model = cp_model.CpModel()
    total = []
    vtx = defaultdict(list)
    swap = defaultdict(list)
    X = {}

    def adj(x):
        return [
            y for y in [x, x + 1, x - 1, x + P.w, x - P.w] if y in P.free and P.adjacent(x, y) <= 1
        ]

    for i in ids:
        g = P.goal[i]
        # Backward reachable sets include wait arcs and hard external trajectories.
        reach = [{g} for _ in range(T + 1)]
        if any(g in occ[t] for t in range(deadline[i], T + 1)):
            return {"proof": "blocked_deadline", "target": target}
        cells = 0
        for t in reversed(range(deadline[i])):
            reach[t] = {
                x
                for y in reach[t + 1]
                for x in adj(y)
                if x not in occ[t] and (x, y) not in swaps[t + 1] and P.adjacent(x, P.start[i]) <= t
            }
            cells += len(reach[t])
            if cells > 60000:
                return {"proof": "layer_guard", "target": target}
        if P.start[i] not in reach[0]:
            return {"proof": "no_single_route", "target": target}
        X[i] = [{P.start[i]: model.new_bool_var("s")}]
        model.add(next(iter(X[i][0].values())) == 1)
        for t in range(1, T + 1):
            incoming = defaultdict(list)
            for x, z in X[i][-1].items():
                possible = []
                for y in adj(x):
                    if y not in reach[t] or (x, y) in swaps[t]:
                        continue
                    a = model.new_bool_var("e")
                    possible.append(a)
                    incoming[y].append(a)
                    if x != y:
                        swap[t, min(x, y), max(x, y)].append(a)
                model.add(sum(possible) == z)
            X[i].append({})
            for y, arcs in incoming.items():
                z = model.new_bool_var("x")
                X[i][-1][y] = z
                model.add(sum(arcs) == z)
                vtx[t, y].append(z)
        # A unit of cost for every time before staying permanently at the goal.
        previous = 0
        for t, row in enumerate(X[i]):
            done = model.new_bool_var("d")
            model.add(done <= row.get(g, 0))
            model.add(done >= previous)
            previous = done
            total.append(1 - done)
        model.add(previous == 1)
    for group in [vtx, swap]:
        for z in group.values():
            if len(z) > 1:
                model.add_at_most_one(z)
    model.add(sum(total) <= target)
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = 1
    s.parameters.random_seed = 19
    s.parameters.max_deterministic_time = 3
    status = s.solve(model)
    rec = dict(
        target=target,
        proof=s.status_name(status),
        branches=s.num_branches,
        conflicts=s.num_conflicts,
    )
    if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
        q = p.copy()
        for i, layers in X.items():
            r = [next(y for y, z in row.items() if s.value(z)) for row in layers]
            while len(r) > 1 and r[-1] == r[-2]:
                r.pop()
            q[i] = r
        P.verify(q)
        rec["counterexample"] = [q[i] for i in ids]
    return rec


if __name__ == "__main__":
    for file in sorted((R / "sipp").glob("*1-early.json.xz")):
        if not file.name.startswith(("maze", "random", "empty", "room")):
            continue
        out = R / "proof" / file.name
        if out.exists():
            continue
        d = read(file)
        state = d["state"]
        m, p, P = state_data(state)
        checks = []
        for x, y in zip(d["groups"], m["menus"]["4"]):
            if not any(o in ["random0", "RandomWalk0", "top"] for o in y["origin"]):
                continue
            rec = check_bound(P, p, x["g"], x["cbs"]["lb"], m["shortest"])
            checks.append(dict(rec, origin=y["origin"], g=x["g"], exact=x["exact"]))
        dump(out, checks)
        print(state, [a["proof"] for a in checks], flush=True)
        assert all("counterexample" not in a for a in checks)
