"""One more matched starting-state check after the review of the native results."""

import os
from pathlib import Path

base = Path(os.environ.get("I01_RAW", "raw"))
os.environ["I01_RAW"] = str(base / "stronger")
from menu import menu
from panel import run
from common import DEV, R, read
from report import closest, save
from verify import audit
import shutil


def main():
    rows = []
    checks = []
    (R / "native").mkdir(exist_ok=True, parents=True)
    for fam in ["random", "empty", "maze", "room", "warehouse", "city"]:
        state = fam + "1-tackle"
        file = state + ".json.xz"
        src = base / "extended" / file
        if not src.exists():
            src = base / "native" / file
        assert read(src)["steps"] == 512
        shutil.copyfile(src, R / "native" / file)
        menu(state)
        run(state)
        z = read(R / "sipp" / file)
        checks.append(dict(state=state, **audit(R / "sipp" / file)))
        m = read(R / "menus" / file)
        for k in [4, 8]:
            q = [d for d in z["groups"] if len(d["g"]) == k]
            r, _ = closest(state, k, q, m["menus"][str(k)], m)
            rows.append(r)
    save("stronger", rows)
    save("stronger_checks", checks)


if __name__ == "__main__":
    main()
