#!/bin/bash
# Empty stand-ins for SDL2 and OpenGL ES to link the program against; the real ones are found when it starts.
cd "$(dirname "$0")/.."; mkdir -p build desktop/lib
for l in 'SDL2 libSDL2-2.0.so.0 SDL_' 'GLESv2 libGLESv2.so.2 gl'; do set -- $l
  cat desktop/src/sdl.blood game/src/gl.blood | grep -oE "= \"$3[A-Za-z0-9_]+\"" | tr -d '="' | sort -u | awk '{print "void "$1"(void){}"}' > "build/$1.c"
  clang -shared -nostdlib -fuse-ld=lld -Wl,-soname,"$2" -o "desktop/lib/lib$1.so" "build/$1.c"; done
