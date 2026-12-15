"""Replay deterministic PBS in isolation. Match the exact paths and search counters."""

from data import BASE, STATES, read, replay, world, table


def main():
    rows = []
    for state in STATES:
        gs = read(BASE / f"sipp/{state}.json.xz")["groups"]
        observed = replay(world(state), [dict(g=x["g"], pbs=True) for x in gs])
        for g, y in zip(gs, observed, strict=True):
            a = g["pbs"]
            assert {k: v for k, v in a.items() if k != "ref"} == {
                k: v for k, v in y.items() if k not in ("g", "ref", "paths")
            }
            assert [g["paths"][j] for j in a["ref"]] == [
                y["paths"][j] for j in y["ref"]
            ]
        rows.append(
            dict(
                state=state,
                matched=len(gs),
                expanded=sum(y["expanded"] for y in observed),
                exhausted=sum(y["status"] != "ok" for y in observed),
            )
        )
        print(state, flush=True)
    table("pbs_isolated", rows)


if __name__ == "__main__":
    main()
