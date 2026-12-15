"""All orders, all archived primary groups. Packed route dictionary per group."""

from data import BASE, OUT, STATES, dump, read, replay, world


def panel(state, tie=0):
    m = read(BASE / f"menus/{state}.json.xz")["menus"]
    jobs = [dict(g=a["g"], tie=tie, pack=True) for k in ("4", "8") for a in m[k]]
    obs = replay(world(state), jobs)
    (OUT / "panel").mkdir(exist_ok=True)
    dump(OUT / f"panel/{state}-t{tie}.json.xz", obs)
    print(
        state,
        tie,
        len(obs),
        sum(len(x["seq"]) for x in obs),
        sum(x["calls"] for x in obs),
        flush=True,
    )


if __name__ == "__main__":
    for s in STATES:
        panel(s)
