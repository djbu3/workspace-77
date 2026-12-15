#!/usr/bin/env bash
set -euo pipefail
# Run from research/step3. Extract the audited C++ definitions without its CLI.
export SCRATCH=$(realpath -m "${SCRATCH:-../../work/step3}")
mkdir -p "$SCRATCH"
sed '/^int main()/,$d' ../i01/src/repair.cpp > "$SCRATCH/step2_low.hpp"
flags=(-std=c++17 -O3 "-I$SCRATCH" -I../i01/src)
if [[ -n "${SYSROOT:-}" ]]; then flags+=("--sysroot=$SYSROOT"); fi
for s in replay certify uncached; do
    out=$s
    if [[ "$s" == certify ]]; then out=bounds; fi
    "${CXX:-g++}" "${flags[@]}" "src/$s.cpp" -o "$SCRATCH/$out"
done
