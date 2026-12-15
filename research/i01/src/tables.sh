#!/usr/bin/env bash
# Offline. No planners are run by this script.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python src/report.py
python src/controls.py
python src/summary.py
python src/figures.py
