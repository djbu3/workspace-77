#!/usr/bin/env bash
# Run explicit development reproduction from research/i01 after setup.sh.
set -eu
source src/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export I01_RAW=${I01_RAW:-"$W/reproduction/raw"}
export I01_TABLES=${I01_TABLES:-"$W/reproduction/tables"}
export I01_FIGURES=${I01_FIGURES:-"$W/reproduction/figures"}
mkdir -p "$I01_RAW" "$I01_TABLES" "$I01_FIGURES"
python src/common.py
python src/native.py
python src/native.py anchor
python src/check_native.py
python src/native.py extend
python src/menu.py
I01_VARIANT=panels python src/panel.py
I01_VARIANT=cross python src/panel.py
python src/panel.py
python src/verify.py panels cross sipp
python src/replay.py
python src/certificate.py
python src/check_root.py
python src/unified.py
python src/learned.py
python src/follow.py
python src/stronger.py
python src/remeasure.py
python src/witness.py
python src/challenges.py
bash src/tables.sh
