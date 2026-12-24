#!/usr/bin/env bash
# Selected arm64e modules from OOSEX darwin/userland/inj26.sh. No system image.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/verify_os.py
src="$PWD/upstream/kernel/components"
out="$PWD/out-24B119"
mkdir -p "$out"
flags=(-arch arm64e -O2 -mios-version-min=16.0 -DHAKIOS_IOS27 -fblocks -framework CoreFoundation -lobjc)
xcrun --sdk iphoneos clang "${flags[@]}" -bundle "$src/audio/audio_plugin.c" -o "$out/HakiosAudio"
for lib in brightness backlight; do
    xcrun --sdk iphoneos clang "${flags[@]}" -dynamiclib -install_name "/hakios/lib/libhakios-$lib.dylib" \
        "$src/brightness/inject_$lib.c" -o "$out/libhakios-$lib.dylib"
done
cd "$out"
for f in HakiosAudio libhakios-{brightness,backlight}.dylib; do
    xcrun lipo "$f" -verify_arch arm64e
done
shasum -a 256 HakiosAudio libhakios-{brightness,backlight}.dylib > SHA256SUMS
shasum -a 256 -c SHA256SUMS
