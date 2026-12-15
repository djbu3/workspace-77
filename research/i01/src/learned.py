"""Inference only. Released Orig weights and Unified feature/model code on their own proposal spaces."""

from unified import *
from menu import proposals
import io
import numpy as np, torch

U = W / "upstream/mapf-lns-unified"
sys.path.insert(0, str(U))
from utils import (
    bfs_shortest_path,
    get_idx_from_agentPaths,
    get_validLoc_bool_map,
    load_config,
    downsample_obstacle_map,
    get_map_degree,
)
from svm.svm_run import gen_svm_feature
from nns.model import NNS

torch.set_num_threads(1)


def unique(items):
    return [list(x) for x in dict.fromkeys(tuple(g) for g in items)]


def svmscore(blob, locs, dist, grid, groups):
    degree = get_map_degree(grid)
    rows = np.array([gen_svm_feature(g, locs, dist, degree)[1] for g in groups])
    diff = np.ptp(rows, axis=0)
    diff[diff == 0] = 1
    norm = (rows - rows.min(axis=0)) / diff
    # Match save_svm_feature precision and SVM-light's linear decision function.
    X = np.array([[float(f"{v:.5f}") for v in row] for row in norm])
    lines = blob.decode().splitlines()
    assert int(lines[1].split()[0]) == 0
    coeff = np.zeros(X.shape[1] + 2)
    for line in lines[11:]:
        vals = line.split("#")[0].split()
        if not vals:
            continue
        for token in vals[1:]:
            i, v = token.split(":")
            coeff[int(i)] += float(v) * float(vals[0])
    return X @ coeff[1 : 1 + X.shape[1]] - float(lines[10].split()[0])


def run(state):
    dest = R / "learned" / (state + ".json.xz")
    if dest.exists():
        return
    m, p, P = native_state(state)
    name = DEV[P.case[:-1]][0]
    grid = get_validLoc_bool_map(files(P.case)[0])[2]
    locs = {int(i): q for i, q in P.json_state(p).items()}
    dist = {str(i): [v] for i, v in enumerate(m["shortest"])}
    gs, svmlog = proposals(P.case, state, "Adaptive", 8, 20, "svm", 1, "1 1 0")
    gs = unique(gs)
    blob = zipfile.ZipFile(W / "svm.zip").read(name + ".model")
    assert digest(blob) == read("src/checkpoints.json")[name + ".model"]
    scores = svmscore(blob, locs, dist, grid, gs)
    sim = pp(state, P, p, gs, "svm")
    rank = np.argsort(scores)[::-1].tolist()
    pick = next((i for i in rank if sim["results"][i]["gain"] > 0), None)
    svm = dict(
        hash=digest(blob),
        log=svmlog,
        groups=gs,
        scores=scores.tolist(),
        rank=rank,
        first=rank[0],
        accepted=pick,
        pp=sim,
    )
    # Original NNS size and proposal type in the Unified reproduction.
    size, kind = (25, "RandomWalkLarge") if name.startswith("random") else (50, "Random")
    items, nlog = proposals(P.case, state, kind, size, 100, "nns", 0, "1 1 0")
    subsets = unique(items)
    valid = [g for g in subsets if 0 < len(g) <= size]
    sd = seed(state, "pad")
    padded = valid + [
        valid[j] for j in np.random.RandomState(sd).choice(len(valid), 100 - len(valid))
    ]
    indices = np.array([g + [-1] * (size - len(g)) for g in padded])
    opts = dict(spatial_pool=1, temporal_pool=1, cutoff=48, map_w=32, map_h=32)
    current, agents, mask = get_idx_from_agentPaths(locs, **opts)
    shortest = {i: bfs_shortest_path(grid, q[0], q[-1]) for i, q in locs.items()}
    assert [len(x) - 1 for x in shortest.values()] == m["shortest"]
    shp = get_idx_from_agentPaths(shortest, **opts)[0]
    obs = downsample_obstacle_map(~grid, spatial_pool=1)
    model = NNS(config=load_config(U / "nns/config" / (name + ".yaml")))
    b = zipfile.ZipFile(W / "nns.zip").read(name + ".pth")
    assert digest(b) == read("src/checkpoints.json")[name + ".pth"]
    weights = torch.load(io.BytesIO(b), weights_only=True, map_location="cpu")
    model.load_state_dict({k.removeprefix("module."): v for k, v in weights.items()})
    batch = [
        torch.tensor(x, dtype=torch.bool if j in [2, 6] else torch.long).unsqueeze(0)
        for j, x in enumerate([current, agents, mask, shp, obs, indices, indices == -1])
    ]
    with torch.inference_mode():
        pred = model.eval()(batch).squeeze().numpy()
    winner = int(pred.argmax())
    first = pbs(state, P, p, padded[0], 20)
    top = first if winner == 0 else pbs(state, P, p, padded[winner], 20)
    nns = dict(
        hash=digest(b),
        log=nlog,
        pad_seed=sd,
        groups=padded,
        scores=pred.tolist(),
        pick=winner,
        strict_mask=first,
        original_mask=top,
    )
    dump(dest, dict(state=state, soc=m["soc"], svm=svm, nns=nns))
    print(state, len(gs), pick, len(valid), winner, first["gain"], top["gain"], flush=True)


if __name__ == "__main__":
    for fam in ["random", "empty"]:
        for i in range(1, 5):
            run(fam + str(i) + "-early")
