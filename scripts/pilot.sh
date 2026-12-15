#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 scripts/tasks.py freeze
python3 scripts/freeze.py
.venv/bin/python scripts/search.py
.venv/bin/python scripts/judge.py
