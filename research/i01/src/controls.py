"""Paired sensitivity analyses using only archived development outcomes."""

from report import *
from itertools import permutations
from statistics import mean


def curve(d, n):
    h = {int(k): v for k, v in d["hist"].items()}
    prev = 0
    v = 0
    for gain, cnt in sorted(h.items()):
        v += gain * (((prev + cnt) / 40320) ** n - (prev / 40320) ** n)
        prev += cnt
    return v


def order_tests():
    rows = []
    sensitivity = []
    enlarged = []
    caps = []
    for file in sorted((R / "sipp").glob("*.xz")):
        z = read(file)
        s = z["state"]
        m = read(R / "menus" / file.name)
        base = dict(state=s, stage=s.split("-")[1], family=m["case"][:-1])
        for k in [4, 8]:
            qs = [d for d in z["groups"] if len(d["g"]) == k]
            origin = m["menus"][str(k)]
            pick = lambda v: select(s, qs, v)
            pbs = [d["pbs"]["gain"] for d in qs]
            t = pick(pbs)
            for n in [1, 2, 4, 8, 16, 32, 64]:
                vals = {}
                for split in "ABE":
                    arr = []
                    for d in qs:
                        refs = sum(d["draws"][split]["refs"], [])
                        assert len(refs) == 64
                        arr.append(
                            mean(
                                max(d["pp"][i]["gain"] for i in refs[a : a + n])
                                for a in range(0, 64, n)
                            )
                        )
                    vals[split] = arr
                x, y, e = [vals[w] for w in "ABE"]
                a, b = pick(x), pick(y)
                rotated = [v[pick(w)] - v[pick(u)] for u, w, v in permutations(vals.values())]
                rec = dict(
                    base,
                    k=k,
                    starts=n,
                    source=a,
                    independent=b,
                    pbs_pick=t,
                    to_pbs=max(pbs) - pbs[a],
                    to_pp=e[b] - e[t],
                    same=e[b] - e[a],
                    absolute_noise=abs(e[b] - e[a]),
                    pick_noise=a != b,
                    rotated_abs=mean(abs(r) for r in rotated),
                    rotated_pbs=mean(max(pbs) - pbs[pick(w)] for w in vals.values()),
                    rotated_reverse=mean(
                        v[pick(w)] - v[t] for w, v in permutations(vals.values(), 2)
                    ),
                )
                if k == 4:
                    expected = [exact_pp(d, n) for d in qs]
                    rec.update(
                        population=max(pbs) - pbs[pick(expected)],
                        population_reverse=max(expected) - expected[t],
                    )
                rows.append(rec)
            a = pick(values(qs, "A"))
            source = values(qs, "A")
            envelope = [d["gain_bounds"] for d in qs]
            winners = [j for j, v in enumerate(pbs) if v == max(pbs)]
            tol = [j for j, v in enumerate(pbs) if max(pbs) - v <= 1]
            tie_choice = max(winners, key=lambda j: source[j])
            E = values(qs, "E")
            for method in [
                "full",
                "walk",
                "nonwalk",
                "native",
                "no_top",
                "no_nested",
                "simple",
                "first10",
            ]:
                idx = []
                for j, x in enumerate(origin):
                    names = [q.rstrip("0123456789") for q in x["origin"]]
                    walk = any("Walk" in q for q in names)
                    native = any(
                        q in ["Adaptive", "RandomWalk", "RandomWalkProb", "Intersection"]
                        for q in names
                    )
                    if dict(
                        full=True,
                        walk=walk,
                        nonwalk=not walk,
                        native=native,
                        no_top=j != 0,
                        no_nested="nested" not in names,
                        simple=j < 5,
                        first10=j < 10,
                    )[method]:
                        idx.append(j)
                if not idx:
                    continue
                v = max(idx, key=lambda j: (source[j], seed("tie", s, qs[j]["g"])))
                sensitivity.append(
                    dict(
                        base,
                        k=k,
                        method=method,
                        size=len(idx),
                        loss=max(pbs[j] for j in idx) - pbs[v],
                        tie_aware_reverse=E[pick(values(qs, "B"))] - E[tie_choice]
                        if method == "full"
                        else None,
                        pbs_winners=len(winners),
                        tol_winners=len(tol),
                    )
                )
            if k == 4:
                small = qs
            else:
                for i in range(3):
                    j = next(j for j, r in enumerate(origin) if "nested" + str(i) in r["origin"])
                    lo = small[i]
                    hi = qs[j]
                    assert set(lo["g"]) < set(hi["g"])
                    assert lo["gain_bounds"][0] <= hi["gain_bounds"][1]
                    enlarged.append(
                        dict(
                            base,
                            pair=i,
                            smaller=lo["pbs"]["gain"],
                            larger=hi["pbs"]["gain"],
                            certified=lo["exact"] != None and hi["exact"] != None,
                            smaller_lower=lo["gain_bounds"][0],
                            larger_upper=hi["gain_bounds"][1],
                        )
                    )
        for name in ["panels", "cross"]:
            f = R / name / file.name
            if not f.exists():
                continue
            early = read(f)
            for i, (d, ref) in enumerate(zip(early["groups"], z["groups"])):
                assert d["g"] == ref["g"]
                if d["exact"] != None:
                    assert ref["gain_bounds"][0] <= d["exact"] <= ref["gain_bounds"][1]
                assert (
                    d["gain_bounds"][0] <= ref["gain_bounds"][1]
                    and ref["gain_bounds"][0] <= d["gain_bounds"][1]
                )
                caps.append(
                    dict(
                        base,
                        version=name,
                        index=i,
                        old_pbs=d["pbs"]["gain"],
                        new_pbs=ref["pbs"]["gain"],
                        root_failed=d["pbs"]["status"] == "root_incomplete",
                        old_exact=d["exact"],
                        new_exact=ref["exact"],
                        agreements=sum(x["gain"] == y["gain"] for x, y in zip(d["pp"], ref["pp"])),
                        orders=len(d["pp"]),
                    )
                )
    save("restart", rows)
    save("menus", sensitivity)
    save("nested", enlarged)
    save("cap_checks", caps)
    x, y = [read(R / "witness" / f"group{i}.json.xz") for i in [3, 12]]
    save(
        "witness_curve",
        [dict(starts=n, delay_group=curve(x, n), walk_group=curve(y, n)) for n in range(1, 257)],
    )
    runs = []
    for f in [R / "follow/maze1-early.json.xz"] + sorted((R / "replicas").glob("*.xz")):
        z = read(f)
        left, right = z["branches"]["toPBS"]["ids"]
        for kind in ["fixed", "adaptive"]:
            a, b = [z["runs"][key][kind] for key in [left, right]]
            for h, (v, w) in enumerate(zip([a["soc"]] + a["progress"], [b["soc"]] + b["progress"])):
                runs.append(dict(seed=a["seed"], mode=kind, step=h, loss=v - w))
    save("witness_paths", runs)


def native_table():
    rows = []
    learn = []
    unified = []
    for f in sorted((R / "native").glob("*.xz")):
        r = read(f)
        c = r["case"]
        assert r.get("ok"), f
        m = read(R / "menus" / (c + "-early.json.xz"))
        alt = R / "extended" / f.name
        end = read(alt) if alt.exists() else r
        assert end["ok"]
        rows.append(
            dict(
                case=c,
                family=c[:-1],
                label=r["label"],
                initial=r["init_cost"],
                soc=r["soc"],
                steps=r["steps"],
                delay=r["soc"] - sum(m["shortest"]),
                initial_match=r["init_cost"] == m["soc"],
                extended=alt.exists(),
                matched_delay=end["soc"] - sum(m["shortest"]),
                matched_steps=end["steps"],
                matched_initial=end["init_cost"],
            )
        )
    save("native", rows)
    for f in sorted((R / "learned").glob("*.xz")):
        r = read(f)
        s = r["svm"]
        n = r["nns"]
        gains = [a["gain"] for a in s["pp"]["results"]]
        learn.append(
            dict(
                state=r["state"],
                n_svm=len(gains),
                svm_first=gains[s["first"]],
                svm_retry=gains[s["accepted"]] if s["accepted"] != None else 0,
                original=n["original_mask"]["gain"],
                strict=n["strict_mask"]["gain"],
                winner=n["pick"],
                unpadded=len(set(tuple(g) for g in n["groups"])),
                svm_no_path=sum(z["reason"] == "no_path_or_limit" for z in s["pp"]["results"]),
            )
        )
    save("learned", learn)
    for f in sorted((R / "unified").glob("*.xz")):
        r = read(f)
        for method, items in [("PBS", r["pbs"]), ("PP", r["pp"]["results"])]:
            for reason, num in Counter(x["reason"] for x in items).items():
                unified.append(dict(state=r["state"], method=method, reason=reason, count=num))
    save("native_status", unified)


if __name__ == "__main__":
    order_tests()
    native_table()
