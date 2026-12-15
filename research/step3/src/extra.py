"""Four-agent contrasts with all archived EECBS and TACKLE alternative parents."""

from data import EXTRA, OUT, STATES, dump, read, replay, source, world

if __name__ == "__main__":
    (OUT / "panel").mkdir(exist_ok=True)
    for state in EXTRA + STATES:
        menu = read(source(state) / f"menus/{state}.json.xz")["menus"]["4"]
        d = world(state)
        for t in [0, 3] if state in EXTRA else [3]:
            z = replay(d, [dict(g=i["g"], tie=t, pack=True) for i in menu])
            dump(OUT / f"panel/{state}-t{t}.json.xz", z)
        print(state, flush=True)
