#!/usr/bin/env bash
# Driver subset of OOSEX workbench/run.sh @ f6255b626910bede2f147b91f763af359119fd9f (MIT).
set -euo pipefail
cd "$(dirname "$0")/../upstream/kernel"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
bash tools/kernel-view.sh "$work/kernel"
python3 arch/arm64/boot/mkidentity.py --placeholder > "$work/identity.h"
python3 tools/gen_headers.py --devices workbench/devices --out "$work/boards" hakios
(source kernel/lib.sh && focaltech_stub > "$work/boards/focaltech_fw.h")
args=(-std=gnu11 -pthread -O1 -Iworkbench -Iworkbench/fakekernel -I"$work/kernel/bsd/dev"
      -I"$work/kernel/bsd" -I"$work/boards" -I"$work" -Iarch/arm64/boot workbench/fakekernel/fakekernel.c)
for driver in scmi_perf thermal_driver battery_driver wifi_sm8750 modem_sm8750 backlight_driver haptic_driver; do
    extra=()
    source_file=workbench/$driver'_test.c'
    if [ "$driver" = thermal_driver ]; then
        extra+=(../../tests/thermal_host.c)
        # Upstream heat/cool scenarios simulate steady state. Explicitly turn off
        # the boot window in the test inputs. Never change the device defaults.
        sed 's/thermal=2 /thermal=2 th_boot_grace=0 /g' "$source_file" > "$work/steady.c"
        source_file="$work/steady.c"
    fi
    "${CC:-cc}" "${args[@]}" "$source_file" "${extra[@]}" -o "$work/fixture"
    cases=$("$work/fixture")
    test -n "$cases"
    for scenario in $cases; do
        echo "== $driver $scenario"
        timeout 120 "$work/fixture" "$scenario"
    done
done
