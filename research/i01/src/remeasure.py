"""Fresh target evaluations for the already selected groups on discordant decisions."""

from panel import *
from choices import *
from verify import Reservations
from report import save


def repeat():
    result = []
    for base in [R, R / "stronger"]:
        for f in sorted((base / "sipp").glob("*.xz")):
            z = read(f)
            s = z["state"]
            if "alternative" in s:
                continue
            x = [d for d in z["groups"] if len(d["g"]) == 8]
            a, t = best_pair(s, x)
            b = select(s, x, values(x, "B"))
            if a == b == t:
                continue
            dest = R / "remeasured" / f.name
            if not dest.exists():
                m = read(base / "menus" / f.name)
                P = Problem(m["case"])
                p = read(base / "native" / f.name)["paths"]
                assert digest(enc(p).encode()) == m["path_hash"]
                jobs = []
                seeds = []
                for j in sorted({a, b, t}):
                    g = x[j]["g"]
                    sd = seed("repeat", s, g)
                    r = random.Random(sd)
                    seeds.append(sd)
                    jobs.append(
                        dict(
                            g=g,
                            orders=[r.sample(range(8), 8) for _ in range(1024)],
                            low_limit=200000,
                            cbs_limit=192,
                            pbs_limit=256,
                        )
                    )
                extra = execute(P, p, jobs)
                ver = Reservations(P, p)
                for i, r in enumerate(extra):
                    r.update(
                        seed=seeds[i],
                        g=jobs[i]["g"],
                        index=sorted({a, b, t})[i],
                        gain_bounds=[r["old"] - r["cbs"]["ub"], r["old"] - r["cbs"]["lb"]],
                        exact=r["cbs"]["gain"] if r["cbs"]["status"] == "optimal" else None,
                    )
                    ver.group(r)
                    assert r["pbs"]["gain"] == x[r["index"]]["pbs"]["gain"]
                dump(dest, dict(state=s, soc=m["soc"], groups=extra))
            draws = {}
            for q in read(dest)["groups"]:
                vals = [r["gain"] for r in q["pp"]]
                draws[q["index"]] = [max(vals[i : i + 8]) for i in range(0, len(vals), 8)]
            result.append(
                dict(
                    state=s,
                    pp_A=a,
                    pp_B=b,
                    pbs=t,
                    pp8_gain=mean(draws[b]),
                    pbs_choice_gain=mean(draws[t]),
                    reverse=mean(draws[b]) - mean(draws[t]),
                    noise=mean(draws[b]) - mean(draws[a]),
                    forward=x[t]["pbs"]["gain"] - x[a]["pbs"]["gain"],
                    zero_batches=sum(g == 0 for g in draws[t]),
                )
            )
            print(result[-1], flush=True)
    save("remeasured", result)


if __name__ == "__main__":
    repeat()
