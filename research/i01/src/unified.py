"""Author binaries on the same paths. Never consume a scalar positive without a witness."""

from panel import *


def native_state(state):
    m, p, P = state_data(state)
    (W / (state + ".json")).write_text(enc(P.json_state(p)))
    return m, p, P


def assess(P, paths, g, log, method):
    r = dict(g=g, log=log, gain=0, feasible=None)

    def bad(reason):
        r["reason"] = reason
        return r

    if method == "pbs":
        v = re.search(r"pbs_replan_cost: (-?\d+)", log)
        if not v or "valid solution : D" not in log or int(v[1]) < 0:
            return bad("no_valid_completion")
    elif "No path" in log:
        return bad("no_path_or_limit")
    val = re.search(r"Improv(?:ed|ement)\s*: (-?\d+)", log)
    if "new paths start" not in log:
        if val and int(val[1]) > 0:
            return bad("unwitnessed_positive")
        return bad("no_accepted_proposal" if val or "No improvement" in log else "unresolved")
    found = {int(i): coords(s, P.w) for i, s in re.findall(r"^agent (\d+) (.+)$", log, re.M)}
    if set(found) != set(g):
        return bad("wrong_ids")
    solution = paths.copy()
    for i, q in found.items():
        solution[i] = q
    try:
        gain = sum(len(x) - 1 for x in paths) - P.verify(solution)
        assert gain == int(val[1]) and gain > 0
    except Exception as e:
        r["feasible"] = False
        return bad("verifier:" + repr(e))
    r.update(gain=gain, feasible=True, reason="accepted")
    return r


def pbs(state, P, p, g, limit=3):
    args = [
        "pbs",
        "--map",
        files(P.case)[0].name,
        "--state",
        state + ".json",
        "--agentNum",
        str(P.n),
        "--cutoffTime",
        str(limit),
        "--replanAgents",
        *map(str, g),
    ]
    try:
        u = sp.run(args, cwd=W, text=True, capture_output=True, timeout=60)
        r = assess(P, p, g, u.stdout + u.stderr, "pbs")
        r.update(rc=u.returncode)
    except sp.TimeoutExpired as e:
        r = dict(g=g, gain=0, reason="wall_limit", feasible=None, log=(e.stdout or b"").decode())
    return dict(r, args=args, seed=0)


def pp(state, P, p, gs, tag):
    sd = seed(state, tag)
    args = [
        "pp",
        "--state",
        state + ".json",
        "--agentNum",
        str(P.n),
        "--map",
        files(P.case)[0].name,
        "--seed",
        str(sd),
    ]
    inp = "".join(
        "--state " + state + ".json --replanAgents " + " ".join(map(str, g)) + "\n" for g in gs
    )
    try:
        u = sp.run(args, cwd=W, input=inp, capture_output=True, text=True, timeout=300)
        rc = u.returncode
        log = u.stdout
        err = u.stderr
    except sp.TimeoutExpired as e:
        rc = "wall_limit"
        log = (e.stdout or b"").decode()
        err = (e.stderr or b"").decode()
    logs = log.split("Enter command: ")[1:]
    outcomes = []
    for i, g in enumerate(gs):
        text = logs[i] if i < len(logs) else ""
        r = assess(P, p, g, text, "pp")
        outcomes.append(r)
    return dict(args=args, seed=sd, results=outcomes, rc=rc, stderr=err)


def probe(state):
    out = R / "unified" / (state + ".json.xz")
    if out.exists():
        return
    m, p, P = native_state(state)
    gs = [x["g"] for x in m["menus"]["8"]]
    draws = pp(state, P, p, [x for x in gs for _ in range(8)], "foreign")
    results = [pbs(state, P, p, g) for g in gs]
    dump(out, dict(state=state, soc=m["soc"], pp=draws, pbs=results))
    print(state, len(results), draws["rc"], sum(x["gain"] for x in results), flush=True)


if __name__ == "__main__":
    for f in DEV:
        for stage in ["early", "late"]:
            s = f + "1-" + stage
            if (R / "menus" / (s + ".json.xz")).exists():
                probe(s)
