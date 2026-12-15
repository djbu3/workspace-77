"""Parse the terminal LNS line separately from InitLNS and verify even stored reruns."""

from common import *


def check(file):
    rec = read(file)
    if "paths" not in rec:
        return rec
    final = [s for s in rec["stdout"].splitlines() if s.startswith("LNS(")][-1]
    cost = Problem(rec["case"]).verify(rec["paths"])
    assert cost == int(re.search(r" solution cost = (\d+)", final)[1])
    rec.update(
        soc=cost,
        init_cost=int(re.search(r"initial solution cost = (\d+)", final)[1]),
        steps=int(re.search(r"[iI]terations = (\d+)", final)[1]) - 1,
        ok=rec["rc"] == 0,
    )
    rec.pop("error", None)
    return rec


if __name__ == "__main__":
    for f in sorted((R / "native").glob("*.xz")):
        x = check(f)
        if not x.get("ok"):
            print(f, x.get("error"))
        if x != read(f):
            dump(f, x)
