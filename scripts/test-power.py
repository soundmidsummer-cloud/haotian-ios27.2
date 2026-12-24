#!/usr/bin/env python3
"""Compile production governor limits, check timebase accounting and profile isolation."""
from pathlib import Path
import subprocess
import tempfile
import runpy

root = Path(__file__).resolve().parents[1]
kernel = root / "upstream/kernel"
src = (kernel / "drivers/board/scmi_perf.c").read_text()
start = src.index("static uint32_t\nhaotian_limit(")
limit = src[start:src.index("\n}", start) + 2]
unit = """#include <assert.h>
#include <stdint.h>
#include <stdbool.h>
#define MIN(x,y) ((x)<(y)?(x):(y))
""" + limit + r"""
int main(void) {
    for (unsigned d = 0; d < 2; d++) {
        unsigned hi = d ? 13 : 15;
        for (unsigned lo = 0; lo < hi; lo++)
        for (unsigned cap = lo; cap <= hi; cap++)
        for (unsigned w = lo; w <= hi; w++) {
            unsigned active = haotian_limit(w, lo, hi, cap, d, false, false);
            unsigned boot = haotian_limit(w, lo, hi, cap, d, true, false);
            unsigned quiet = haotian_limit(w, lo, hi, cap, d, false, true);
            assert(active == MIN(w, cap));
            assert(lo <= quiet && quiet <= boot && boot <= active);
        }
    }
    assert(haotian_limit(13,0,13,13,1,true,false)==10);
    assert(haotian_limit(13,0,13,13,1,false,true)==5);
    assert(haotian_limit(15,0,15,15,0,false,true)==6);
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "power"
    subprocess.run(["cc", "-Wall", "-Werror", "-std=c11", "-x", "c", "-", "-o", str(exe)],
                   input=unit, text=True, check=True)
    subprocess.run([str(exe)], check=True)

patch = kernel / "kernel/patches/0002-platform-arm64.patch"
subprocess.run(["git", "apply", "--numstat", str(patch)], cwd=kernel, stdout=subprocess.DEVNULL, check=True)
text = patch.read_text()
for ins in ("eor x1, x1, x1, lsr #5", "ubfx x1, x1, #8, #4", "add x3, x3, x1, lsl #7",
            "hakios_tb_emulated[16][16]", "add x2, x2, x2, lsr #2"):
    assert ins in " ".join(text.split()), ins
mpidrs = [i << 8 for i in range(6)] + [0x10000, 0x10100]
assert [((m ^ (m >> 5)) >> 8) & 15 for m in mpidrs] == [0,1,2,3,4,5,8,9]
assert "quiet = swaps != 0 && now - last_motion >= quiet_span" in src
check = runpy.run_path(str(root / "scripts/pack-adb-metal.py"))["check_args"]
pack = dict(metal_mode=2, var_apfs=0, fb_console_keep=0)
line = ("-v rd=md0 root_apfs=ufs_darwin2 ufs_probe=4 cpus=8 metal=2 ignition_level=1 "
        "ht_power=1 adreno8=14 adreno8_preempt=0 cputop=10 park_small=0 thermal=2 "
        "th_boot_grace=30 th_trip=720 th_clear=640 th_critical=950 th_period_ms=500 "
        "scmi_perf=2 diag=1 tl_console=0")
for mode in (0,1):
    check(line + f" tb24={mode}", pack)
for bad in (line, line + " tb24=2", line + " tb24=1 tb24=0", line + " tb24=1 ufs_write=1",
            line.replace("th_critical=950","th_critical=1020") + " tb24=0"):
    try:
        check(bad, pack)
    except ValueError:
        continue
    raise AssertionError(bad)
print("PASS governor bounds, timer bins, thermal guard and profile isolation")
