"""Targeted challenges after inspecting diagnostics. Never used to count prevalence."""

from unified import *
from choices import *
from report import exact_pp, save


def run():
    checks = []
    for file in sorted((R / "sipp").glob("*.xz")):
        state = file.name.split(".")[0]
        if "alternative" in state:
            continue
        for k in (4, 8):
            items = [d for d in read(file)["groups"] if len(d["g"]) == k]
            a, b = best_pair(state, items)
            if a == b and not (state == "maze2-early" and k == 4):
                continue
            if k == 4 and state == "maze2-early":
                a = select(state, items, [exact_pp(d, 32) for d in items])
            out = R / "challenge" / f"{state}-{k}.json.xz"
            if not out.exists():
                m, p, P = native_state(state)
                other = R / "unified" / file.name
                if k == 8 and other.exists():
                    tests = read(other)["pbs"]
                else:
                    tests = [pbs(state, P, p, d["g"], 20) for d in items]
                dump(out, dict(state=state, k=k, soc=m["soc"], tests=tests))
            tests = read(out)["tests"]
            assert [z["g"] for z in tests] == [d["g"] for d in items]
            assert all(z["gain"] <= d["gain_bounds"][1] for z, d in zip(tests, items))
            v = [z["gain"] for z in tests]
            checks.append(
                dict(
                    state=state,
                    k=k,
                    starts=32 if k == 4 and state == "maze2-early" else 8,
                    source=a,
                    target=b,
                    own_loss=items[b]["pbs"]["gain"] - items[a]["pbs"]["gain"],
                    native_delta=v[b] - v[a],
                    native_loss=max(v) - v[a],
                    native_best=max(v),
                    failures=sum(
                        z["reason"] not in ["accepted", "no_accepted_proposal"] for z in tests
                    ),
                )
            )
            print(checks[-1], flush=True)
    save("challenges", checks)
    m, p, P = native_state("warehouse1-late")
    out = R / "challenge/timeout.json.xz"
    if not out.exists():
        rows = [
            z
            for z in read(R / "unified/warehouse1-late.json.xz")["pbs"]
            if z["reason"] == "no_valid_completion"
        ]
        dump(out, [pbs("warehouse1-late", P, p, z["g"], 20) for z in rows])


if __name__ == "__main__":
    run()
