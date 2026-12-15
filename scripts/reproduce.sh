#!/bin/bash
# Run from the release root. A new, sibling directory protects the archived observation.
set -euo pipefail
old="$PWD"
dest="${1:-../geometric-replay}"
mkdir "$dest"
cp -R scripts "$dest/"
mkdir -p "$dest"/{evidence,work,logs}
cp evidence/{commit,debs.tsv,requirements.txt,history_search.json,collector_git.txt} "$dest/evidence/"
cd "$dest"
git clone https://github.com/punkfab/pcb-corpus.git work/pcb-corpus
git -C work/pcb-corpus checkout --detach "$(cat evidence/commit)"
collect=$(cut -d' ' -f1 evidence/collector_git.txt)
for name in collect.py manifest.json; do
    to=work/collect.py
    if [ "$name" = manifest.json ]; then to=work/collector.json; fi
    curl -fsSL --retry 2 "https://raw.githubusercontent.com/punkfab/circuit-skills/$collect/evals/corpus/$name" -o "$to"
done
test "$(git hash-object work/collect.py)" = "$(cut -d' ' -f2 evidence/collector_git.txt)"
test "$(git hash-object work/collector.json)" = 76640e9918e515f9b0eb48110d60035dad0a0359
uv venv --python /usr/bin/python3 .venv
uv pip install -r evidence/requirements.txt
python3 scripts/debs.py
test "$(scripts/k9 version)" = 9.0.8
python3 scripts/collector.py
.venv/bin/python scripts/partition.py
cmp "$old/evidence/split.csv" evidence/split.csv
python3 scripts/license_screen.py
python3 scripts/replay.py original excluded nodru default all
python3 scripts/exclusions.py
python3 scripts/repeat.py
bash scripts/font.sh && bash scripts/fonttest.sh
python3 scripts/history.py get
cmp "$old/evidence/upstream_files.csv" evidence/upstream_files.csv
python3 scripts/history.py
scripts/k9 py scripts/revisions.py
scripts/k9 py scripts/lineage_detail.py
scripts/k9 py scripts/native.py extract
scripts/k9 py scripts/extra_geometry.py
bash scripts/pilot.sh
.venv/bin/python scripts/replicate.py
python3 scripts/results.py
python3 scripts/match_cases.py "$old"
python3 scripts/refill_control.py
.venv/bin/python scripts/papers.py
.venv/bin/python scripts/papers.py --text
cmp "$old/evidence/papers.csv" evidence/papers.csv
