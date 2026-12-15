"""Read only development parents, their frozen menus and the two witnesses."""

import csv
import hashlib
import json
import lzma
import os
import subprocess
from pathlib import Path

BASE = Path("../i01/raw")
OUT = Path("results")
WORK = Path(os.getenv("SCRATCH", "../../work/step3"))
DEV = Path(os.getenv("DEV", os.getenv("ORIG", "../../work/i01")))
MAPS = dict(
    maze="maze-32-32-2",
    room="room-32-32-4",
    random="random-32-32-20",
    empty="empty-32-32",
    warehouse="warehouse-10-20-10-2-1",
    city="Paris_1_256",
)
STATES = [f"{f}{i}-{s}" for f in MAPS for i in range(1, 5) for s in ("early", "late")]
EXTRA = [f"{f}1-{s}" for f in MAPS for s in ("alternative", "tackle")]


def source(state):
    assert state in STATES + EXTRA
    return BASE / "stronger" if state.endswith("-tackle") else BASE


M1 = "maze1-early"
M2 = "maze2-early"


def read(file):
    with lzma.open(file) as f:
        return json.load(f)


def dump(file, x):
    with lzma.open(file, "wt", preset=1) as f:
        json.dump(x, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")


def table(name, rows):
    with (OUT / (name + ".csv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def witness(i):
    assert i in (3, 12)
    return read(BASE / f"witness/group{i}.json.xz")


def archive(state, k):
    assert state in STATES + EXTRA and k in (4, 8)
    groups = read(source(state) / f"sipp/{state}.json.xz")["groups"]
    return [x for x in groups if len(x["g"]) == k]


def world(state):
    assert state in STATES + EXTRA
    case = state.split("-")[0]
    name = MAPS[case[:-1]]
    hashes = json.loads((BASE / "input_sha256.json").read_text())

    def inp(s):
        b = (DEV / s).read_bytes()
        if hashlib.sha256(b).hexdigest() != hashes[s]:
            raise ValueError(s)
        return b.decode().splitlines()

    rows = inp(name + ".map")[4:]
    scen = inp(f"{name}-random-{case[-1]}.scen")[1:]
    w = len(rows[0])
    f = read(source(state) / f"native/{state}.json.xz")
    paths = f["paths"]
    assert len(scen) >= len(paths) and sum(len(p) - 1 for p in paths) == f["soc"]
    for p, row in zip(paths, scen):
        sx, sy, gx, gy = map(int, row.split()[4:8])
        assert (p[0], p[-1]) == (sy * w + sx, gy * w + gx)
    return dict(rows=rows, paths=paths)


def replay(d, jobs):
    z = subprocess.run(
        [str(WORK / "replay")],
        input=json.dumps(dict(**d, jobs=jobs)),
        text=True,
        capture_output=True,
        check=True,
    )
    res = list(map(json.loads, z.stdout.splitlines()))
    assert len(res) == len(jobs)
    return res


def generate():
    d = world(M1)
    for i in [3, 12]:
        a = witness(i)
        for t in range(8):
            (x,) = replay(d, [dict(g=a["g"], tie=t)])
            dump(OUT / f"g{i}-t{t}.json.xz", x)
    d = world(M2)
    group = archive(M2, 4)
    for tie in range(8):
        x = replay(d, [dict(g=a["g"], tie=tie) for a in group])
        dump(OUT / f"maze2-t{tie}.json.xz", x)


if __name__ == "__main__":
    generate()
