#!/bin/bash
# Plays the scenes of scenes.mjs with web/crawler-audio.js in Chromium and with this package, natively and as WebAssembly,
# and holds them against each other. Everything goes to native/build/sound: WAV files to listen to in browser/ and blood/.
#   native/sound/compare/run.sh [strict]     strict: the browser's playback rates as the standard has them, see browser.js
set -e; export PATH=$HOME/.blood/bin:$PATH; HERE=$(cd "$(dirname "$0")" && pwd); OUT=$HERE/../../build/sound${1:+-$1}; mkdir -p "$OUT"/{ws/sound,ws/hear,bank,blood}; OUT=$(cd "$OUT" && pwd)
# A workspace of its own, so that nothing else in the project has to build.
cp -r "$HERE"/../package.blood "$HERE"/../src "$OUT/ws/sound/"; cp -r "$HERE"/package.blood "$HERE"/src "$OUT/ws/hear/"; echo 'Workspace { members: ["sound", "hear"], toolchain: "0.0.25" }' > "$OUT/ws/workspace.blood"
cd "$OUT/ws"; blood test --release; blood build hear.main --release -o "$OUT/hear"; blood build hear.web.root --release --target wasm32-unknown-unknown --emit cdylib -o "$OUT/hear.wasm"
cd "$HERE"; "$OUT/hear" bank "$OUT/bank"; node bank.mjs "$OUT/bank"
node browser.mjs "$OUT" $1; "$OUT/hear" "$OUT/scenes" "$OUT/blood"; node wasm.mjs "$OUT/hear.wasm" "$OUT"; node compare.mjs "$OUT"
