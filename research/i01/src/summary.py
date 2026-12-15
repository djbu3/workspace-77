"""Balanced estimates and checks that connect paper tables to individual records."""

from report import *
from collections import Counter


def load(name):
    return pd.read_csv(T / (name + ".csv"))


def summary():
    d = load("states").query("stage!='alternative'")
    assert len(d) == 96 and set(d.family) == set(DEV)
    a = load("follow")
    assert len(a) == 48
    rr = load("remeasured").set_index("state")
    res = []
    for r in d.to_dict("records"):
        k = r["k"]
        s = r["state"]
        if k == 8:
            r.update(a.loc[a.state == s].iloc[0].to_dict())
            r["fresh_reverse"] = rr.loc[s, "reverse"] if s in rr.index else 0
        res.append(r)
    df = pd.DataFrame(res)
    df["stage"] = "both"
    cols = [
        "pbs_best",
        "pp_best",
        "pbs_top",
        "pbs_RandomWalk",
        "pbs_RandomWalkProb",
        "oracle_rule_gap",
        "pp_rule_gap",
        "positive",
        "material",
        "loss_to_pbs",
        "loss_to_pp",
        "repeat_to_pbs",
        "fresh_reverse",
        "noise_abs",
        "common_tol",
        "common_eval",
        "joint",
        "common_exact",
        "pct_delay",
        "pct_soc",
        "reversals",
        "material_reversals",
        "menu_low",
        "menu_high",
        "orderable",
        "certified_best",
        "pbs_gap_min",
        "pbs_gap_max",
        "pp_gap_min",
        "pp_gap_max",
        "toPBS_adaptive_128",
        "toPBS_fixed_128",
        "toPP_adaptive_128",
        "toPP_fixed_128",
    ]
    summarize(df, cols, "pooled")
    alt = load("stronger")
    assert len(alt) == 12
    initial = load("native")
    assert len(initial) == 177
    assert (
        initial.query(
            "label in ['walk','greedy','late','uniform','roulette','tackle']"
        ).matched_steps
        == 512
    ).all()
    stats = []
    for ver in ["panels", "cross", "sipp"]:
        rows = read(R / f"verified_{ver}.json")
        counts = sum((Counter(r) for r in rows.values()), Counter())
        stats.append(dict(version=ver, **counts))
    save("verification", stats)
    for file in (R / "bfs").glob("*.xz"):
        assert all(x["root"] == sum(x["single_costs"]) for x in read(file))
    assert all(not x.get("counterexample") for f in (R / "proof").glob("*.xz") for x in read(f))
    # Detect restart crossings using exact integer numerators at k=4.
    record = []
    for f in sorted((R / "sipp").glob("*.xz")):
        z = read(f)
        s = z["state"]
        if s.endswith("alternative"):
            continue
        q = [d for d in z["groups"] if len(d["g"]) == 4]
        p = [x["pbs"]["gain"] for x in q]
        for n in range(1, 65):
            scale = 24**n
            numerators = [
                sum(
                    g * ((i + 1) ** n - i**n)
                    for i, g in enumerate(sorted(a["gain"] for a in x["pp"]))
                )
                for x in q
            ]
            a = select(s, q, numerators)
            record.append(
                dict(
                    state=s,
                    starts=n,
                    pick=a,
                    expected=numerators[a] / scale,
                    pbs=p[a],
                    loss=max(p) - p[a],
                )
            )
    save("four_exact", record)
    print("Primary menus", len(df), "primary groups", df.groups.sum())


if __name__ == "__main__":
    summary()
