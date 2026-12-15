"""Build pinned releases locally, without installing system packages."""

import os, sys, subprocess as sp, concurrent.futures as cf
from pathlib import Path

W = Path(os.environ["W"])
D = W / "deps"
targets = dict(
    gen="mapf-lns-unified/exe/lns-removal-replan",
    lns="MAPF-LNS",
    tackle="counterfactual-mapf-lns",
    pbs="mapf-lns-unified/exe/pbs-replan",
    pp="mapf-lns-unified/exe/pp-replan",
    ml="LNS-ML/MAPF-ML-LNS",
)


def build(name):
    root = W / "upstream" / targets[name]
    out = W / ("build-" + name)
    out.mkdir(exist_ok=True)
    flags = [
        os.environ["CXX"],
        "--sysroot=" + str(D),
        "-std=c++14",
        "-DNDEBUG",
        "-O2",
        "-w",
        "-Iinc",
        "-Iinc/CBS",
        "-Iinc/PIBT",
        "-I" + str(D / "usr/include/eigen3"),
    ]

    def run(*args):
        sp.run(flags + list(args), cwd=root, check=True)

    prefix = out / "pre.hpp"
    if not prefix.exists():
        prefix.write_text(
            "#include <bits/stdc++.h>\n#include <boost/heap/pairing_heap.hpp>\n#include <boost/unordered_map.hpp>\n#include <boost/unordered_set.hpp>\n"
        )
    if not prefix.with_suffix(".hpp.gch").exists():
        run("-x", "c++-header", prefix)

    def obj(path):
        dest = out / (str(path.relative_to(root)).replace("/", "_") + ".o")
        if not dest.exists() or dest.stat().st_mtime < path.stat().st_mtime:
            run("-include", prefix, "-c", path, "-o", dest)
        return dest

    with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as pool:
        files = list(pool.map(obj, sorted((root / "src").rglob("*.cpp"))))
    run(*files, "-o", W / name, "-lboost_program_options", "-lboost_filesystem", "-lpthread")
    print("Built", name, flush=True)


for name in sys.argv[1:]:
    build(name)
