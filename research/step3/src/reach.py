"""Independent synchronous reachability. No priority search, safe intervals or heuristics."""

from functools import lru_cache
from itertools import permutations

from data import M1, M2, OUT, read, table, world


class Grid:
    def __init__(self, d):
        self.paths = d["paths"]
        self.w = w = len(d["rows"][0])
        self.free = sum(
            1 << i for i, ch in enumerate("".join(d["rows"])) if ch in ".GS"
        )
        self.left = sum(1 << i for i in range(0, w * len(d["rows"]), w))
        self.right = self.left << (w - 1)

    def valid(self, i, p):
        assert p and (p[0], p[-1]) == (self.paths[i][0], self.paths[i][-1])
        assert all(v >= 0 and (self.free >> v) & 1 for v in p)
        assert all(
            abs(a % self.w - b % self.w) + abs(a // self.w - b // self.w) <= 1
            for a, b in zip(p, p[1:])
        )

    def mask(self, p, h, park=True):
        # At t exclude occupied destinations and reverse-edge destinations.
        # Directions below are keyed by the *searcher's* step.
        v = [1 << x for x in p]
        tail = v[-1] if park else 0
        v += [tail] * (h + 1 - len(p))
        edges = {j: [0] * (h + 1) for j in (1, -1, self.w, -self.w)}
        for t, (a, b) in enumerate(zip(p, p[1:]), 1):
            if a != b:
                edges[a - b][t] = 1 << a
        return [v, *edges.values()]

    def distance(self, i, res, first_touch=False, trace=False):
        p = self.paths[i]
        w = self.w
        v, e1, e2, e3, e4 = res
        n = len(v) - 1
        start = 1 << p[0]
        goal = 1 << p[-1]
        assert not (start & v[0])
        hold = 0
        if not first_touch:
            assert not v[-1] & goal
            hold = next((t + 1 for t in range(n, -1, -1) if v[t] & goal), 0)
        avail = start
        t = 0
        layers = []
        while True:
            if trace:
                layers.append(avail)
            if avail & goal and t >= hold:
                return (t, layers) if trace else t
            prev = avail
            t += 1
            if t <= n:
                moves = (
                    (prev << 1 & ~self.left & ~e1[t])
                    | (prev >> 1 & ~self.right & ~e2[t])
                    | (prev << w & ~e3[t])
                    | (prev >> w & ~e4[t])
                )
            else:
                moves = (
                    (prev << 1 & ~self.left)
                    | (prev >> 1 & ~self.right)
                    | prev << w
                    | prev >> w
                )
            avail = (prev | moves) & self.free & ~v[min(n, t)]
            if not avail or (t > n and prev == avail):
                return (None, layers) if trace else None

    def query(self, i, fixed, vanish=(), first_touch=False, trace=False):
        # Reserve an additional tick so disappearance after the last listed
        # move is distinguished from indefinite parking.
        h = max(map(len, fixed.values()), default=1)
        m = [[0] * (h + 1) for _ in range(5)]
        for a, p in fixed.items():
            m = combine(m, self.mask(p, h, a not in vanish))
        return self.distance(i, m, first_touch, trace)


def combine(x, y):
    return [[a | b for a, b in zip(left_index, r)] for left_index, r in zip(x, y)]


def check(grid, x):
    g = x["g"]
    paths = x["paths"]
    k = len(g)
    h = max(map(len, paths + grid.paths))
    masks = [grid.mask(p, h) for p in paths]
    root = [[0] * (h + 1) for _ in range(5)]
    for i, p in enumerate(grid.paths):
        grid.valid(i, p)
        if i not in g:
            root = combine(root, grid.mask(p, h))

    @lru_cache(maxsize=128)
    def reservations(ids):
        if not ids:
            return root
        return combine(reservations(ids[:-1]), masks[ids[-1]])

    seen = {}
    for order, row in zip(permutations(range(k)), x["refs"], strict=True):
        assigned = []
        for j in order:
            b = row[j]
            key = (j, tuple(sorted(assigned)))
            if key in seen:
                assert seen[key] == b
            else:
                res = reservations(key[1])
                expected = grid.distance(g[j], res)
                if b == -1:
                    assert expected is None
                else:
                    p = paths[b]
                    grid.valid(g[j], p)
                    assert len(p) - 1 == expected
                    assert all(not a & c for a, c in zip(masks[b][0], res[0]))
                    # Edge masks for two opposite moves use different origin
                    # cells. Test the actual chosen destination explicitly.
                    for t, (a, c) in enumerate(zip(p, p[1:]), 1):
                        if a != c:
                            idx = {1: 1, -1: 2, grid.w: 3, -grid.w: 4}[c - a]
                            assert not res[idx][t] & (1 << c)
                seen[key] = b
            if b == -1:
                break
            assigned.append(b)
        assert len(assigned) == sum(b >= 0 for b in row)
    assert len(seen) == x["calls"]
    reservations.cache_clear()
    return dict(
        calls=len(seen),
        unreachable=sum(j == -1 for j in seen.values()),
        orders=len(x["refs"]),
    )


if __name__ == "__main__":
    log = []
    for state in (M1, M2):
        grid = Grid(world(state))
        for tie in range(8):
            xs = (
                [(i, read(OUT / f"g{i}-t{tie}.json.xz")) for i in (3, 12)]
                if state == M1
                else enumerate(read(OUT / f"maze2-t{tie}.json.xz"))
            )
            for idx, x in xs:
                log.append(dict(state=state, tie=tie, group=idx, **check(grid, x)))
            print(state, tie, flush=True)
    table("independent_search", log)
