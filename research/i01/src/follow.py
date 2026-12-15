"""Paired conventional continuations after an eight-agent decision."""

from choices import *
from panel import state_data
import tempfile, subprocess as sp, sys


def table(rows):
    return "".join(str(len(r)) + " " + " ".join(map(str, r)) + "\n" for r in rows)


def continuation(P, p, sd, tape=None, steps=128):
    m, s, n = files(P.case)
    method = "Random" if tape else "Adaptive"
    args = f"resume -m {m} -a {s} --agentNum={n} -t 120 --seed={sd} --maxIterations={steps} --destroyStrategy={method} --banditAlgo=Roulette --algorithm=canonical --k=32 --outputPaths=finish"
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        d = Path(tmp)
        (d / "start").write_text(table(p))
        env = dict(os.environ, I01_SEED=str(sd), RESUME="1")
        if tape:
            env["TAPE"] = "1"
            (d / "tape").write_text(table(tape))
        t = sp.run(args.split(), text=True, cwd=d, capture_output=True, env=env, timeout=180)
        record = dict(
            seed=sd,
            method="replay" if tape else "adaptive",
            rc=t.returncode,
            stdout=t.stdout,
            stderr=t.stderr,
            soc=P.verify(p),
        )
        if not (d / "finish").exists() or t.returncode:
            record["error"] = "no_valid_finish"
            return record
        q = [coords(line, P.w) for line in (d / "finish").read_text().splitlines()]
        record["cost"] = P.verify(q)
        progress = [int(a) for a in re.findall("^SOC (\\d+) ", t.stdout, re.M)]
        groups = [list(map(int, a.split())) for a in re.findall("^ORDER (.+)", t.stdout, re.M)]
        assert len(groups) == len(progress)
        if tape:
            assert groups == tape
        reconstructed = p.copy()
        for a, r in re.findall(r"^ROUTE (\d+) (.+)", t.stdout, re.M):
            reconstructed[int(a)] = list(map(int, r.split()))
        assert q == reconstructed and progress[-1] == record["cost"]
        assert all(a >= b for a, b in zip([record["soc"]] + progress, progress))
        record.update(progress=progress, orders=groups, final_hash=digest(enc(q).encode()))
        return record


def run(file, repeat=0):
    state = file.name.split(".")[0]
    if "alternative" in state:
        return
    dest = R / "follow" / file.name if not repeat else R / "replicas" / f"maze{repeat}.json.xz"
    if dest.exists():
        return
    m, p, P = state_data(state)
    items = [d for d in read(file)["groups"] if len(d["g"]) == 8]
    pp, b = best_pair(state, items)
    target = select(state, items, values(items, "B"))
    out = dict(
        state=state, soc=m["soc"], pick_A=pp, pick_B=target, pick_PBS=b, branches={}, runs={}
    )
    scenarios = {"toPBS": (pp, b, "pbs"), "toPP": (b, target, "pp"), "noise": (pp, target, "pp")}
    starts = {}
    for label, (left, right, how) in scenarios.items():
        pair = []
        for j in [left, right]:
            q = outcome(p, items[j], how)
            h = digest(enc(q).encode())
            pair.append(h)
            starts[h] = q
        cost = [P.verify(starts[h]) for h in pair]
        out["branches"][label] = dict(ids=pair, immediate=cost[0] - cost[1])
    needed = {h for v in out["branches"].values() if v["ids"][0] != v["ids"][1] for h in v["ids"]}
    if needed:
        sd = seed("follow", state) if not repeat else seed("follow", state, repeat)
        out["seed"] = sd
        base = continuation(P, p, sd)
        out["untreated"] = base
        for h in sorted(needed):
            q = starts[h]
            adaptive = base if q == p else continuation(P, q, sd)
            fixed = continuation(P, q, sd, base["orders"])
            assert "cost" in adaptive and "cost" in fixed
            out["runs"][h] = dict(adaptive=adaptive, fixed=fixed)
    dump(dest, out)
    print(state, len(needed), [v["immediate"] for v in out["branches"].values()], flush=True)


if __name__ == "__main__":
    for f in sorted((R / "sipp").glob("*.xz")):
        run(f)

    if (R / "sipp/maze1-early.json.xz").exists():
        for i in range(1, 4):
            run(R / "sipp/maze1-early.json.xz", i)
