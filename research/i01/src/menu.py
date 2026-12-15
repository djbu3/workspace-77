"""Construct menus before any repair comparisons. Preserve rejected proposals and duplicates."""

from common import *
from check_native import check
import subprocess as sp, random, concurrent.futures as cf, sys


def proposals(case, state, kind, k, num, tag, uniform=0, weights="1 1 1"):
    statefile = W / (state + ".json")
    sd = seed(state, kind, k, tag)
    args = [
        "gen",
        "--map",
        files(case)[0].name,
        "--agentNum",
        str(files(case)[2]),
        "--state",
        statefile.name,
        "--seed",
        str(sd),
        "--num_subset",
        str(num),
        "--neighborSize",
        str(k),
        "--destroyStrategy",
        kind,
        "--uniform_neighbor",
        str(uniform),
        "--replan",
        "0",
    ]
    try:
        t = sp.run(
            args,
            cwd=W,
            input="--state " + statefile.name + " --adaptive_weight " + weights + "\n",
            env=dict(os.environ, I01_SEED=str(sd)),
            capture_output=True,
            text=True,
            timeout=45,
        )
        log = dict(seed=sd, cmd=args, rc=t.returncode, stdout=t.stdout, stderr=t.stderr)
        g = (
            [list(map(int, m.split())) for m in re.findall("removal_set: ([0-9 ]+)", t.stdout)]
            if t.returncode == 0
            else []
        )
    except sp.TimeoutExpired as e:
        log = dict(
            seed=sd,
            cmd=args,
            rc="timeout",
            stdout=(e.stdout or b"").decode(),
            stderr=(e.stderr or b"").decode(),
        )
        g = []
    return g, log


def menu(state):
    case = state.split("-")[0]
    out = R / "menus" / (state + ".json.xz")
    if out.exists():
        return
    base = R / "native" / (state + ".json.xz")
    if not base.exists():
        return
    rec = check(base)
    if not rec.get("ok"):
        return
    P = Problem(case)
    paths = rec["paths"]
    gapfile = W / (case + ".lengths")
    if not gapfile.exists():
        dump(gapfile, P.lengths())
    lengths = read(gapfile)
    order = sorted(range(P.n), key=lambda i: lengths[i] + 1 - len(paths[i]))
    j = W / (state + ".json")
    j.write_text(enc(P.json_state(paths)))
    data = dict(
        state=state,
        case=case,
        soc=rec["soc"],
        shortest=lengths,
        delay=rec["soc"] - sum(lengths),
        path_hash=digest(enc(paths).encode()),
        logs={},
        menus={},
    )
    for k in [4, 8]:
        groups = {}

        def add(name, ids):
            g = tuple(sorted(ids))
            assert len(set(g)) == len(ids) and set(ids) <= set(range(P.n))
            if len(g) == k:
                groups.setdefault(g, []).append(name)

        add("top", order[:k])
        rng = random.Random(seed(state, k, "menu"))
        for i in range(2):
            add("random" + str(i), rng.sample(range(P.n), k))
        for i in range(2):
            add("delay" + str(i), rng.sample(order[: 4 * k], k))
        for kind, count in [
            ("RandomWalk", 5),
            ("RandomWalkProb", 4),
            ("Intersection", 2),
            ("Adaptive", 3),
        ]:
            gs, log = proposals(case, state, kind, k, count, "menu")
            data["logs"][kind + str(k)] = log
            for i, g in enumerate(gs):
                add(kind + str(i), g)
        if k == 8:
            for i, x in enumerate(data["menus"][4][:3]):
                add("nested" + str(i), list(x["g"]) + [a for a in order if a not in x["g"]][:4])
        data["menus"][k] = [dict(g=g, origin=v) for g, v in groups.items()]
    dump(out, data)
    print(state, data["delay"], [len(x) for x in data["menus"].values()], flush=True)


if __name__ == "__main__":
    states = [
        c + "-" + a
        for a in ["early", "late", "alternative"]
        for c in CASES
        if a != "alternative" or c.endswith("1")
    ]
    with cf.ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as pool:
        list(pool.map(menu, states))
