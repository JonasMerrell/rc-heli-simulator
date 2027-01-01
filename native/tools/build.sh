#!/bin/bash
# Builds the Blood version:   native/tools/build.sh [desktop|web|shot|all]
#   desktop   build/rock-crawler/   the program for a Linux PC, with its data; start it with rock-crawler.sh in there
#   web       build/crawler.html    the page for a browser, one file
#   shot      build/shot-bin        draws and plays without a window, for the tools that compare
# SDL2_LIB=<libSDL2-2.0.so.0> puts that SDL2 beside the program; without it the one of the computer is used.
# SYSROOT=<folder with the libc6-dev and libgcc-dev of an older Linux, for example Ubuntu 22.04> makes a program that also
# runs on systems that old, on any 64-bit PC processor of the last fifteen years. Without it it is for this computer.
# The physics are the browser version's own, copied without their tests.
set -eo pipefail; export PATH="$HOME/.blood/bin:$PATH"; cd "$(dirname "$0")/.."; what=${1:-all}; mkdir -p build/sim/sim
cat > build/sim/package.blood <<'P'
/// GooSky Legend S1 flight simulator: the flight model, flight controller and flying lessons.
/// Freestanding: compiled to WebAssembly with no host imports and driven by `web/`.
Package {
    name: "heli"
    src: "sim"
    entry: "heli.root"
    caps: []
    test_caps: []
    ffi: Ffi { symbols: ["heli_*"] }
}
P
for f in build/sim/sim/*.blood; do [ -e "../sim/$(basename "$f")" ] || rm -f "$f"; done
for f in ../sim/*.blood; do case $f in *_tests.blood) ;; *) cmp -s "$f" "build/sim/sim/$(basename "$f")" || cp "$f" build/sim/sim/ ;; esac; done
bash tools/stubs.sh; tell() { grep -v '^ok' | tail -40 || true; }
if [ $what = desktop ] || [ $what = all ]; then
  D=build/rock-crawler; mkdir -p $D/lib
  if [ -n "$SYSROOT" ]; then
    mkdir -p build/cc; G=$(ls -d "$SYSROOT"/usr/lib/gcc/x86_64-linux-gnu/* | tail -1); 
    # Blood asks clang which linker to take and then calls that itself. It gets one that leaves out the packed kind of
    # addresses, which only newer systems can read.
    printf '#!/bin/sh\nexec "%s" "$@" -z nopack-relative-relocs\n' "$(clang -print-prog-name=ld.lld)" > build/cc/ld.lld
    { printf '#!/bin/sh\nset -- --target=x86_64-unknown-linux-gnu --sysroot="%s" --gcc-install-dir="%s" -fuse-ld=lld "$@"\n' "$SYSROOT" "$G"
      printf 'case " $* " in *" -### "*) "%s" "$@" 2>&1 | sed '"'"'s#"[^" ]*/ld\.lld[^" ]*"#"%s"#'"'"' >&2 ;; *) exec "%s" "$@" ;; esac\n' "$(command -v clang)" "$PWD/build/cc/ld.lld" "$(command -v clang)"; } > build/cc/clang
    chmod +x build/cc/ld.lld; chmod +x build/cc/clang
    export BLOOD_CC="$PWD/build/cc/clang" BLOOD_CPU="${BLOOD_CPU:-x86-64-v2}"
  fi
  blood build desktop.main --release -o $D/rock-crawler 2>&1 | tell; [ -L $D/data ] && rm $D/data; node tools/maps.mjs $D/data
  [ -n "$SDL2_LIB" ] && cp "$SDL2_LIB" $D/lib/libSDL2-2.0.so.0
  printf '#!/bin/sh\n# Starts Rock Crawler, with the SDL2 in lib/ if there is one.\nD=$(dirname "$(readlink -f "$0")")\nLD_LIBRARY_PATH="$D/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" exec "$D/rock-crawler" "$@"\n' > $D/rock-crawler.sh; chmod +x $D/rock-crawler.sh; cp ../LICENSE $D/LICENSE.txt; cp NOTICE.txt $D/
fi
if [ $what = shot ] || [ $what = all ]; then blood build shot.main --release -o build/shot-bin 2>&1 | tell; node tools/maps.mjs build/data; fi
if [ $what = web ] || [ $what = all ]; then blood build page.root --release --target wasm32-unknown-unknown --emit cdylib -o build/game.wasm 2>&1 | tell; node tools/pack.mjs build/crawler.html; fi
