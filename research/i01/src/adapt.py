"""Minimal reproducibility and I/O edits applied to clean pinned upstream files."""

from pathlib import Path
import os, subprocess

base = Path(os.environ["W"]) / "upstream"
for pkg in [
    "MAPF-LNS",
    "counterfactual-mapf-lns",
    "mapf-lns-unified/exe/lns-removal-replan",
    "mapf-lns-unified/exe/pp-replan",
]:
    path = base / pkg
    for file in ["src/driver.cpp", "src/LNS.cpp"]:
        s = subprocess.check_output(["git", "show", "HEAD:" + file], cwd=path).decode()
        s = s.replace(
            '// lns.writePathsToFile("path.txt");', 'if(succ) lns.writePathsToFile("path.txt");'
        )
        s = s.replace("srand(time(NULL));", 'srand(vm["seed"].as<int>());')
        s = s.replace(
            "std::getline(std::cin, input);", "if (!std::getline(std::cin, input)) break;"
        )
        if "std::random_device" in s:
            s = """#include <random>
#include <cstdlib>
static unsigned draw_seed() {
  static std::mt19937 rng(std::stoul(std::getenv("I01_SEED")));
  return rng();
}
""" + s.replace("std::random_device{}()", "draw_seed()").replace(
                "std::random_device rd;", "auto rd = draw_seed;"
            )
        if s != (path / file).read_text():
            (path / file).write_text(s)
