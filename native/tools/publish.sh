#!/bin/bash
# Puts the page of the Blood version where tools/serve.py finds it, as /crawler. The server need not be restarted.
#   native/tools/publish.sh          the page from native/build/crawler.html (build it first: native/tools/build.sh web)
#   native/tools/publish.sh three    back to the three.js version that was there before
set -eo pipefail; cd "$(dirname "$0")/../.."; W=dist/www; K=dist/three-js; mkdir -p $K
[ -e $K/rock-crawler.html ] || cp -p $W/rock-crawler.html $W/rock-crawler.zip $K/
if [ "$1" = three ]; then cp -p $K/rock-crawler.html $W/.new.html; else cp native/build/crawler.html $W/.new.html; fi
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp $W/.new.html "$T/rock-crawler.html"; python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED).write(sys.argv[2], "rock-crawler.html")' $W/.new.zip "$T/rock-crawler.html"
mv $W/.new.html $W/rock-crawler.html; mv $W/.new.zip $W/rock-crawler.zip; ls -la $W $K
