"""Original anytime runs. Preserve commands, native traces and independently checked endpoints."""

from common import *
import sys, subprocess as sp, tempfile, concurrent.futures as cf

POLICIES = {
    "early": ("Adaptive", "canonical", 0),
    "late": ("Adaptive", "canonical", 512),
    "uniform": ("Random", "canonical", 512),
    "walk": ("RandomWalk", "canonical", 512),
    "greedy": ("RandomWalk", "greedy", 512),
    "roulette": ("RandomWalk", "roulette", 512),
    "tackle": ("RandomWalk", "tackle-roulette", 512),
    "alternative": ("Adaptive", "canonical", 0),
}


def run(job, extension=False):
    case, label = job
    m, s, n = files(case)
    loc = R / ("extended" if extension else "native") / f"{case}-{label}.json.xz"
    if loc.exists():
        return
    P = Problem(case)
    if label in POLICIES:
        strategy, algorithm, steps = POLICIES[label]
        init = "EECBS" if label == "alternative" else "PP"
        sd = seed("start", case)
        args = f"tackle -m {m.name} -a {s.name} --agentNum={n} -t 15 --seed={sd} --maxIterations={steps} --destroyStrategy={strategy} --banditAlgo=Roulette --algorithm={algorithm} --k=32 --initAlgo={init} --outputPaths=path.txt --stats=stats"
    else:
        sd = 0
        args = f"lns -m {m.name} -a {s.name} -k {n} -t 60 --initAlgo=EECBS --replanAlgo={label} --destoryStrategy=RandomWalk --neighborSize=4 --maxIterations=1000000 --stats=stats"
    if extension:
        args = args.replace("-t 15 ", "-t 180 ")
    rec = dict(case=case, label=label, args=args, seed=sd)
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        d = Path(tmp)
        for a in [s, m]:
            (d / a.name).symlink_to(a)
        try:
            t = sp.run(
                args.split(),
                cwd=d,
                env=dict(os.environ, I01_SEED=str(sd)),
                capture_output=True,
                text=True,
                timeout=300,
            )
            rec.update(stdout=t.stdout, stderr=t.stderr, rc=t.returncode)
            rec["trace"] = {p.name: p.read_text() for p in d.glob("stats*")}
            if (d / "path.txt").exists():
                lines = (d / "path.txt").read_text().splitlines()
                if args.startswith("lns"):
                    paths = [[int(i) for i in row.strip(",").split(",")] for row in lines[1:]]
                else:
                    paths = [coords(row, P.w) for row in lines]
                rec["paths"] = paths
                cost = P.verify(paths)
                check = int(
                    re.search(
                        r" solution cost = (\d+)",
                        [line for line in t.stdout.splitlines() if line.startswith("LNS(")][-1],
                    ).group(1)
                )
                assert cost == check, (cost, check)
                rec["soc"] = cost
                rec["init_cost"] = int(
                    re.search(
                        "initial solution cost = (\\d+)",
                        [line for line in t.stdout.splitlines() if line.startswith("LNS(")][-1],
                    ).group(1)
                )
                rec["steps"] = (
                    int(
                        re.search(
                            r"[iI]terations = (\d+)",
                            [line for line in t.stdout.splitlines() if line.startswith("LNS(")][-1],
                        ).group(1)
                    )
                    - 1
                )
                rec["ok"] = t.returncode == 0
            else:
                rec["error"] = "no solution output"
        except Exception as e:
            rec["error"] = repr(e)
        dump(loc, rec)
        print(case, label, rec.get("soc"), rec.get("steps"), rec.get("error", ""), flush=True)


if __name__ == "__main__":
    if "extend" in sys.argv:
        jobs = []
        for f in sorted((R / "native").glob("*.xz")):
            x = read(f)
            if 0 < x.get("steps", 0) < 512:
                jobs.append((x["case"], x["label"]))
        with cf.ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda q: run(q, True), jobs))
        sys.exit()
    if "anchor" in sys.argv:
        jobs = [("random1", a) for a in ["PP", "CBS", "EECBS"]]
    else:
        jobs = [(c, a) for a in POLICIES for c in CASES if a != "alternative" or c.endswith("1")]
    with cf.ThreadPoolExecutor(int(os.getenv("JOBS", 2))) as pool:
        list(pool.map(run, jobs))
