"""Development allowlist, plain-text Moving AI inputs and independent path checks."""

import os, hashlib, json, lzma, re, zipfile
from pathlib import Path
from collections import deque

W = Path(os.environ["W"])
R = Path(os.getenv("I01_RAW", "raw"))
DEV = dict(
    random=("random-32-32-20", 150),
    empty=("empty-32-32", 350),
    room=("room-32-32-4", 90),
    maze=("maze-32-32-2", 60),
    warehouse=("warehouse-10-20-10-2-1", 250),
    city=("Paris_1_256", 450),
)
CASES = [f"{f}{n}" for f in DEV for n in range(1, 5)]


def seed(*args):
    return int(hashlib.sha256("|".join(map(str, args)).encode()).hexdigest()[:7], 16)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def enc(o):
    return json.dumps(o, separators=(",", ":"), allow_nan=False)


def dump(p, x):
    p = Path(p)
    p.parent.mkdir(exist_ok=True, parents=True)
    if p.suffix == ".xz":
        with lzma.open(p, "wt", preset=2) as f:
            f.write(enc(x) + "\n")
    else:
        p.write_text(json.dumps(x, indent=1, allow_nan=False) + "\n")


def read(p):
    with lzma.open(p, "rt") if str(p).endswith(".xz") else open(p) as f:
        return json.load(f)


def files(case):
    assert case in CASES
    name, n = DEV[case[:-1]]
    return W / (name + ".map"), W / (name + "-random-" + case[-1] + ".scen"), n


def prepare():
    manifest = {}
    for case in CASES:
        m, s, n = files(case)
        for p, z, prefix in [(m, "mapf-map", ""), (s, "mapf-scen-random", "scen-random/")]:
            with zipfile.ZipFile(W / (z + ".zip")) as f:
                b = f.read(prefix + p.name)
            manifest[p.name] = digest(b)
            p.write_bytes(b)
    out = R / "input_sha256.json"
    if Path("raw/input_sha256.json").exists():
        assert read("raw/input_sha256.json") == manifest
    if out.exists():
        assert read(out) == manifest
    else:
        dump(out, manifest)


class Problem:
    def __init__(self, case):
        self.case = case
        m, s, self.n = files(case)
        self.rows = m.read_text().splitlines()[4:]
        w = self.w = len(self.rows[0])
        self.free = {
            y * w + x for y, row in enumerate(self.rows) for x, c in enumerate(row) if c in ".GS"
        }
        self.start, self.goal = [], []
        for line in s.read_text().splitlines()[1 : self.n + 1]:
            x, y, u, v = map(int, line.split()[4:8])
            self.start.append(y * w + x)
            self.goal.append(v * w + u)
        assert len(set(self.start)) == len(set(self.goal)) == self.n

    def adjacent(self, a, b):
        return abs(a % self.w - b % self.w) + abs(a // self.w - b // self.w)

    def lengths(self):
        out = []
        for a, b in zip(self.start, self.goal):
            q = deque([(a, 0)])
            seen = {a}
            while q:
                x, d = q.popleft()
                if x == b:
                    break
                for y in [x - self.w, x + self.w, x - 1, x + 1]:
                    if y in self.free and y not in seen and self.adjacent(x, y) == 1:
                        seen.add(y)
                        q.append((y, d + 1))
            assert x == b
            out.append(d)
        return out

    def route(self, i, p):
        if not p or p[0] != self.start[i] or p[-1] != self.goal[i]:
            raise ValueError(("endpoint", i))
        if any(x not in self.free for x in p):
            raise ValueError(("obstacle", i))
        if any(self.adjacent(x, y) > 1 for x, y in zip(p, p[1:])):
            raise ValueError(("step", i))
        if len(p) > 1 and p[-2] == p[-1]:
            raise ValueError(("terminal padding", i))

    def verify(self, paths):
        assert len(paths) == self.n
        for i, p in enumerate(paths):
            self.route(i, p)
        for t in range(1, max(map(len, paths))):
            occ = set()
            edges = set()
            for i, p in enumerate(paths):
                a = p[min(t - 1, len(p) - 1)]
                b = p[min(t, len(p) - 1)]
                if b in occ or (b, a) in edges:
                    raise ValueError(("collision", i, t, a, b))
                occ.add(b)
                edges.add((a, b))
        return sum(len(p) - 1 for p in paths)

    def json_state(self, paths):
        return {str(i): [divmod(x, self.w) for x in p] for i, p in enumerate(paths)}


def coords(s, w):
    return [int(a) * w + int(b) for a, b in re.findall(r"\((\d+),\s*(\d+)\)", s)]


if __name__ == "__main__":
    prepare()
