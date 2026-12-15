#!/usr/bin/env bash
# Run from research/i01. All installations and third-party code go into ignored scratch.
set -eu
mkdir -p ../../work/i01/{pkg,deps,upstream}
W=$(realpath ../../work/i01)
if [ ! -x "$W/.venv/bin/python" ]; then uv venv --python 3.11.16 "$W/.venv"; fi
uv pip install --python "$W/.venv/bin/python" -r src/requirements.txt --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
fetch_file(){
    if [ ! -f "$2" ]; then
        curl -fsSL --retry 3 "$1" -o "$2.partial"
        mv "$2.partial" "$2"
    fi
}
while read -r url pkg size hash; do
    fetch_file "$url" "$W/pkg/$pkg"
    echo "${hash#SHA512:}  $W/pkg/$pkg" | sha512sum -c -
    dpkg-deb -x "$W/pkg/$pkg" "$W/deps"
done < src/ubuntu.tsv
source src/env.sh
mkdir -p "$D/usr/include/nlohmann"
fetch_file https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp "$D/usr/include/nlohmann/json.hpp"
echo "9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6  $D/usr/include/nlohmann/json.hpp" | sha256sum -c -
get_code(){
    target="$W/upstream/${1#*/}"
    if [ ! -d "$target/.git" ]; then
        git init -q "$target"
        git -C "$target" remote add origin "https://github.com/$1.git"
        git -C "$target" fetch --depth 1 origin "$2"
        git -C "$target" checkout --detach FETCH_HEAD
    fi
    test "$(git -C "$target" rev-parse HEAD)" = "$2"
}
get_code Jiaoyang-Li/MAPF-LNS 95785de66f8fbdb91fed871e1a56c8c563f39b1f
get_code hta1996/LNS-ML 994e958bb345ac6b6b045c4e5984e8e79e0f394d
get_code mit-wu-lab/mapf_neural_neighborhood_search 35968af0aa7a55ba8a7a8901a16b32087c33f435
get_code thomyphan/counterfactual-mapf-lns 02f091a3d3d4124c81bed2e0c173bba38fa43bf4
get_code ChristinaTan0704/mapf-lns-unified d8fab81b25b564fe23c278298ac989f092bbb7d7
uni="$W/upstream/mapf-lns-unified"
git -C "$uni" config submodule.exe/pbs-replan.url https://github.com/ChristinaTan0704/PBS-LNS.git
git -C "$uni" submodule update --init --depth 1 -- exe/pbs-replan exe/pp-replan exe/lns-removal-replan
for name in mapf-map mapf-scen-random; do
    fetch_file "https://movingai.com/benchmarks/mapf/$name.zip" "$W/$name.zip"
done
for name in nns svm; do
    url=$(grep -Eo 'https://www.dropbox.com/[^)]+' "$uni/docs/$name.md" | head -1 | sed 's/dl=0/dl=1/')
    fetch_file "$url" "$W/$name.zip"
done
python src/common.py
python src/adapt.py
python src/build.py tackle pbs pp lns gen
python src/resume_build.py
"$CXX" --sysroot="$D" -std=c++17 -O3 src/repair.cpp -o "$W/interval"
patch --silent -o "$W/bounded.cpp" src/repair.cpp < src/bounded.patch
patch --silent -o "$W/unbounded.cpp" "$W/bounded.cpp" < src/preflight.patch
"$CXX" --sysroot="$D" -std=c++17 -O3 "$W/bounded.cpp" -o "$W/controlled"
"$CXX" --sysroot="$D" -std=c++17 -O3 "$W/unbounded.cpp" -o "$W/repair"
