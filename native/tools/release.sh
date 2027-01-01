#!/bin/bash
# Everything for a release: the page, the program for Linux and the app for Android, in native/build/release.
#   VERSION=1.0.0 SYSROOT=<see build.sh> SDL2_LIB=<libSDL2-2.0.so.0> ANDROID_HOME=.. ANDROID_NDK_HOME=.. KEY=<key.p12> native/tools/release.sh
set -eo pipefail; cd "$(dirname "$0")/.."; : "${VERSION:?which version}" "${SYSROOT:?}" "${SDL2_LIB:?}" "${KEY:?the key of the releases before}"; export VERSION KEY
R=$PWD/build/release; rm -rf "$R" build/rock-crawler; mkdir -p "$R"
SYSROOT= bash tools/build.sh web; cp build/crawler.html "$R/rock-crawler-$VERSION.html"
bash tools/build.sh desktop; tar -C build --owner=0 --group=0 -czf "$R/rock-crawler-$VERSION-linux-x86_64.tar.gz" rock-crawler
bash tools/build-android.sh; cp build/rock-crawler-android.apk "$R/rock-crawler-$VERSION-android-arm64.apk"
(cd "$R" && sha256sum * > SHA256SUMS && ls -l && cat SHA256SUMS)
