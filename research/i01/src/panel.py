"""Cross every frozen group with every controlled solver, with no outcome filtering."""

from common import *
import itertools, random, subprocess as sp, concurrent.futures as cf, sys, time

VARIANT = os.environ.get("I01_VARIANT", "sipp")
BIN = {"sipp": "interval", "panels": "repair", "cross": "controlled"}[VARIANT]


def state_data(state):
    m = read(R / "menus" / (state + ".json.xz"))
    p = read(R / "native" / (state + ".json.xz"))["paths"]
    assert digest(enc(p).encode()) == m["path_hash"]
    return m, p, Problem(m["case"])


def configs(state, g, paths, lengths):
    k = len(g)
    ids = list(range(k))
    orders = list(itertools.permutations(ids)) if k == 4 else []

    def position(order):
        key = tuple(order)
        if key not in idx:
            idx[key] = len(orders)
            orders.append(key)
        return idx[key]

    idx = {q: i for i, q in enumerate(orders)}
    priority = {
        "delay": position(sorted(ids, key=lambda i: lengths[g[i]] - len(paths[g[i]]))),
        "long": position(sorted(ids, key=lambda i: -lengths[g[i]])),
        "short": position(sorted(ids, key=lambda i: lengths[g[i]])),
        "id": position(ids),
    }
    draws = {}
    for split in ["A", "B", "E"]:
        sd = seed("pp", state, g, split)
        rng = random.Random(sd)
        draws[split] = dict(
            seed=sd, refs=[[position(rng.sample(ids, k)) for _ in range(8)] for _ in range(8)]
        )
    return dict(
        g=g,
        priority=priority,
        draws=draws,
        orders=orders,
        pbs_limit=256,
        cbs_limit=512 if k == 4 else 192,
        low_limit=200000 if VARIANT == "sipp" else 30000,
    )


def execute(P, paths, jobs):
    inp = enc(dict(rows=P.rows, paths=paths, jobs=jobs))
    return json.loads(sp.run([BIN], input=inp, capture_output=True, text=True, check=True).stdout)


def run(state):
    file = R / VARIANT / (state + ".json.xz")
    if file.exists():
        return
    m, paths, P = state_data(state)
    t = time.time()
    jobs = [configs(state, x["g"], paths, m["shortest"]) for k in ["4", "8"] for x in m["menus"][k]]
    results = execute(P, paths, jobs)
    for job, res in zip(jobs, results):
        job.pop("orders")
        res.update(job)
        c = res["cbs"]
        res.update(
            gain_bounds=[res["old"] - c["ub"], res["old"] - c["lb"]],
            exact=res["old"] - c["ub"] if c["status"] == "optimal" else None,
        )
    dump(file, dict(state=state, soc=m["soc"], path_hash=m["path_hash"], groups=results))
    print(
        state,
        len(results),
        sum(x["exact"] is not None for x in results),
        round(time.time() - t, 2),
        flush=True,
    )


if __name__ == "__main__":
    states = [p.name.split(".")[0] for p in sorted((R / "menus").glob("*.xz"))]
    if VARIANT == "panels":
        states = [f + "1-early" for f in DEV if f != "city"]
    if VARIANT == "cross":
        states = [s for s in states if s.endswith("-early") and s[:5] not in ["city3", "city4"]]
    with cf.ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as pool:
        list(pool.map(run, sys.argv[1:] or states))
