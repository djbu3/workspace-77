#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export DEV=$(realpath "${DEV:-../../work/i01}")
export SCRATCH=$(realpath -m "${SCRATCH:-../../work/step3}")
mkdir -p "$SCRATCH" figures results/detail results/panel
if [[ -n "${PYTHONOPTIMIZE:-}" ]]; then echo 'Assertions required' >&2; exit 2; fi
(cd ../i01 && sha256sum --quiet -c SHA256SUMS)
case "${1:-tables}" in
    full)
        bash src/build.sh
        for s in integrity data panel extra fresh stress; do python "src/$s.py"; done
        ;;
    check) bash src/build.sh ;;
    tables) ;;
    *) echo 'Use full, check or tables' >&2; exit 2 ;;
esac
if [[ "${1:-tables}" != tables ]]; then
    python src/reach.py
    python src/check_packed.py
    python src/check_pbs.py
fi
for s in witness_audit mechanism crosschecks decision landscape predict summarize diagnostics charts tests; do
    python "src/$s.py"
done
if command -v node >/dev/null; then node src/check_viewer.cjs; fi
