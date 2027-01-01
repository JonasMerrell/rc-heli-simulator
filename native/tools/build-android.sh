#!/bin/bash
# Builds the Blood version as an Android app: native/build/rock-crawler-android.apk
#   ANDROID_HOME=<sdk with build-tools and a platform> ANDROID_NDK_HOME=<ndk 27 or newer> VERSION=1.0.0 KEY=<key.p12> native/tools/build-android.sh
# Needs a JDK of 17 or newer, cmake, ninja and zip. It fetches SDL2 once. For 64-bit ARM, Android 9 and newer.
# KEY is made if it is not there. Keep it, and never in git: an update only installs over an app that was signed with the same key.
set -eo pipefail; export PATH="$HOME/.blood/bin:$PATH"; cd "$(dirname "$0")/.."; ROOT=$PWD; VERSION=${VERSION:-0.0.1}; KEY=${KEY:-$ROOT/build/android/key.p12}
: "${ANDROID_HOME:?where is the Android SDK}" "${ANDROID_NDK_HOME:?where is the NDK}"; export ANDROID_NDK_HOME
TOOLS=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1); PLATFORM=$(ls -d "$ANDROID_HOME"/platforms/android-3[4-9]* | sort -V | tail -1)/android.jar
BIN=$(echo "$ANDROID_NDK_HOME"/toolchains/llvm/prebuilt/*/bin); A=build/android; mkdir -p $A/stubs; bash tools/build.sh none

# SDL2, from its own release.
SDL=SDL2-2.32.10; SUM=5f5993c530f084535c65a6879e9b26ad441169b3e25d789d83287040a9ca5165
if [ ! -f $A/libSDL2.so ]; then
  [ -f $A/$SDL.tar.gz ] || curl -fsSL -o $A/$SDL.tar.gz https://github.com/libsdl-org/SDL/releases/download/release-2.32.10/$SDL.tar.gz
  echo "$SUM  $A/$SDL.tar.gz" | sha256sum -c -; tar xf $A/$SDL.tar.gz -C $A
  cmake -S $A/$SDL -B $A/sdl -G Ninja -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28 \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS="-ffile-prefix-map=$PWD/$A/=" -DSDL_STATIC=OFF -DSDL_TEST=OFF -DCMAKE_SHARED_LINKER_FLAGS=-Wl,-z,max-page-size=16384 > $A/sdl.log
  ninja -C $A/sdl >> $A/sdl.log; "$BIN/llvm-strip" -o $A/libSDL2.so $A/sdl/libSDL2.so
fi

# The game. It links against empty stand-ins, here with the names and for the chip of Android; afterwards those of the computer come back.
trap 'bash tools/stubs.sh' EXIT
for l in SDL2 GLESv2; do "$BIN/clang" --target=aarch64-linux-android28 -shared -nostdlib -Wl,-soname,lib$l.so -o desktop/lib/lib$l.so build/$l.c; done
# For any 64-bit ARM chip. Built for cortex-a55 or cortex-a76, even a small program hangs now and then on Android's emulator.
BLOOD_CPU=${BLOOD_CPU:-generic} blood build desktop.main --release --emit cdylib --target aarch64-unknown-linux-android28 -o $A/libmain.so 2>&1 | grep -v '^ok' || true
"$BIN/llvm-readelf" -d $A/libmain.so | grep NEEDED; "$BIN/llvm-readelf" -lW $A/libmain.so | grep LOAD | head -1

# The app: the data without a folder, as the game asks for it.
rm -rf $A/app $A/classes; mkdir -p $A/app/lib/arm64-v8a $A/app/assets $A/classes; node tools/maps.mjs $A/app/assets; cp ../LICENSE $A/app/assets/LICENSE.txt; cp NOTICE.txt $A/app/assets/
javac -nowarn -Xlint:-options --release 11 -cp "$PLATFORM" -d $A/classes $A/$SDL/android-project/app/src/main/java/org/libsdl/app/*.java $(find android/java -name '*.java') 2> $A/javac.log || { cat $A/javac.log; exit 1; }
"$TOOLS/d8" --release --min-api 28 --lib "$PLATFORM" --output $A/app $(find $A/classes -name '*.class')
cp $A/libmain.so $A/libSDL2.so $A/app/lib/arm64-v8a/
"$TOOLS/aapt2" compile --dir android/res -o $A/res.zip
IFS=. read -r a b c <<< "$VERSION"
"$TOOLS/aapt2" link -o $A/bare.apk -I "$PLATFORM" --manifest android/AndroidManifest.xml --min-sdk-version 28 --target-sdk-version 35 --version-code $((a * 10000 + b * 100 + c)) --version-name "$VERSION" $A/res.zip
# Libraries lie in it unpacked, so that Android loads them from there; the rest is packed.
(cd $A/app && zip -q -6 -r ../bare.apk classes.dex assets && zip -q -0 -r ../bare.apk lib)
"$TOOLS/zipalign" -f -P 16 4 $A/bare.apk $A/even.apk
[ -f "$KEY" ] || (umask 077; mkdir -p "$(dirname "$KEY")"; keytool -genkeypair -keystore "$KEY" -storetype PKCS12 -storepass rockcrawler -alias game -keyalg RSA -keysize 3072 -validity 20000 -dname "CN=Rock Crawler" 2>/dev/null)
"$TOOLS/apksigner" sign --ks "$KEY" --ks-pass pass:rockcrawler --ks-key-alias game --out build/rock-crawler-android.apk $A/even.apk; rm -f build/*.idsig
"$TOOLS/apksigner" verify --verbose build/rock-crawler-android.apk | grep -E 'Verified|v2|v3'; ls -l build/rock-crawler-android.apk $A/libmain.so
