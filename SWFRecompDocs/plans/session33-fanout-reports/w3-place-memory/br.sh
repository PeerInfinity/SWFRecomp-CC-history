#!/bin/bash
# br.sh TREE OUT FILE
s=$(find $1/SWFModernRuntime/src $1/SWFModernRuntime/lib -name $3 | head -1); I=$1/SWFModernRuntime/include
gcc -c -O0 -std=c17 -w -fno-strict-aliasing -D_POSIX_C_SOURCE=200809L -D_GNU_SOURCE -DUSE_WEBGPU -I$GFX_BUILD -I$I -I$I/actionmodern -I$I/libswf -I$I/memory -I$I/rendering -I$I/audio -I$1/SWFModernRuntime/lib/c-hashmap -I$DAWN_INSTALL/include $(pkg-config --cflags freetype2 2>/dev/null) -o $2/${3%.c}.o $s 2>&1 | grep "error" | head -5 | sed "s/^/$3 /"
