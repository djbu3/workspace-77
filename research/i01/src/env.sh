# Source from research/i01
export W=$(realpath ../../work/i01)
export D=$W/deps
export LD_LIBRARY_PATH=$D/usr/lib/x86_64-linux-gnu
export PATH=$W/.venv/bin:$W:$PATH
export CXX=$D/usr/bin/x86_64-linux-gnu-g++-15
mkdir -p "$D/lib64"
for lib in libc.so.6 libm.so.6 libmvec.so.1 libgcc_s.so.1 libpthread.so.0 libdl.so.2 librt.so.1; do
    if ! test -e "$LD_LIBRARY_PATH/$lib"; then ln -s /usr/lib/x86_64-linux-gnu/$lib "$LD_LIBRARY_PATH/$lib"; fi
done
if ! test -e "$D/lib64/ld-linux-x86-64.so.2"; then ln -s /lib64/ld-linux-x86-64.so.2 "$D/lib64/"; fi
