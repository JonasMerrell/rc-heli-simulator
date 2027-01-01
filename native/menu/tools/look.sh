#!/bin/bash
# Pictures of the Blood version's menu, in a workspace of its own so that nobody else's half-finished package is in the way.
#   native/menu/tools/look.sh [part of a scene's name]        needs native/build/menu/data, see data.mjs
set -e
here=$(cd "$(dirname "$0")/.." && pwd); out=$here/../build/menu; ws=$out/ws; export PATH=$HOME/.blood/bin:$PATH
mkdir -p "$ws/menu" "$ws/look" "$out/blood"; # Of what the whole game takes from elsewhere, only the reader of pictures.
python3 -c "import re, sys; t = open(sys.argv[1]).read(); print('Lock {\n  deps: [\n' + ''.join(b for b in re.findall(r'    LockedDep \{.*?\n    \}\n', t, re.S) if 'name: \"image\"' in b) + '  ]\n}')" "$here/../package.lock" > "$ws/package.lock"
rsync -a --delete "$here/package.blood" "$here/src" "$ws/menu/"; rsync -a --delete "$here/look/package.blood" "$here/look/src" "$ws/look/"
printf '/// The menu alone.\nWorkspace {\n    members: ["menu", "look"]\n    toolchain: "0.0.25"\n}\n' > "$ws/workspace.blood"
cd "$ws"; blood build look.main --release -o "$out/look-bin" 2>&1 | grep -v '^ok' || true
"$out/look-bin" "$out/data" "$out/blood" "$1"
