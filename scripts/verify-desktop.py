#!/usr/bin/env python3
"""Windows offline check of the H-165 ADB pair against a separately recorded report hash."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

sys.dont_write_bytecode = True
pack = runpy.run_path(str(Path(__file__).with_name("pack-adb-metal.py")))
require, verify = pack["require"], pack["verify"]


def check_bundle(folder, digest, sha, dual, power=None):
    raw = (folder / "report.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "report hash mismatch")
    meta = json.loads(raw)
    require(meta["schema"] == "hakios.adb-metal/1" and meta["ready"] is True and
            meta["offline_only"] is False and not meta["missing"], "not a complete same-commit package")
    require(re.fullmatch(r"[a-f0-9]{40}", sha) and meta["boot"]["repo_head"] ==
            meta["boot"]["artifact"]["manifest_head"] == sha, "wrong kernel build")
    resident = (folder / "resident.img").read_bytes()
    payload = (folder / "p8-adb.xnup").read_bytes()
    verify(resident, meta["outputs"]["resident.img"], "resident.img")
    verify(payload, meta["outputs"]["p8-adb.xnup"], "p8-adb.xnup")
    require(len(payload) <= pack["LIMIT"] - 4096, "payload overflow")
    _, entries = pack["unpack"](resident, meta["uefi-opendu"]["bytes"])
    require([k for k, _ in entries] == ["loader.efi", "usb-driver"], "resident must have no kernel")
    items = pack["boot"].payload_entries(payload)
    require([k for k, _ in items] == ["loader.efi", "kernel", "ramdisk", "usb-driver", "identity", "cmdline"]
            and pack["boot"].payload(items) == payload, "bad XNUP layout")
    for key, data in items:
        verify(data, meta["xnup_entries"][key], key)
    parts = dict(items)
    for key, data in entries:
        require(parts[key] == data, "resident/payload differ: " + key)
    verify(parts["identity"], pack["IDNT_164"], "H-164 identity")
    verify(parts["loader.efi"], meta["uefi-loader"], "ADB loader")
    require(parts["usb-driver"] == pack["haotian_usb_recipe"](), "wrong USB recipe")
    line = meta["boot"]["cmdline"]
    require(parts["cmdline"] == line.encode() + b"\0", "different cmdline")
    pack["check_args"](line, dict(var_apfs=0, fb_console_keep=0, metal_mode=2))
    expected = {"adreno8=14", "adreno8_preempt=" + str(int(dual)), "adreno8_dcvs_drain=0",
                "gpu_coherent=1", "adsp_sm8750=1", "audio_sm8750=1", "gpu_evidence=1",
                "diag=1", "th_boot_grace=90", "thermal=2", "th_trip=720", "th_clear=640",
                "th_critical=950", "th_period_ms=500", "dpu_flip=1", "dpu_scale=1"}
    if power:
        require(not dual and b"ht-power: tb24=" in parts["kernel"], "need H-167 single-ring kernel")
        expected.remove("th_boot_grace=90")
        expected.update({"th_boot_grace=30", "ht_power=1", "park_small=0", "cputop=10",
                         "tb24=1" if power == "balanced" else "tb24=0"})
    require(expected <= set(line.split()), "unexpected GPU, audio or thermal profile")
    require(b"HakiosGPU: sample submit index=" in parts["kernel"] and
            b"HakiosGPU: sample done index=" in parts["kernel"], "GPU tracing missing from XNU")
    return meta["outputs"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--report-sha256", required=True)
    p.add_argument("--sha", required=True, help="full CI commit")
    p.add_argument("--dual", action="store_true", help="expect the experimental dual ring profile")
    p.add_argument("--power", choices=("balanced", "native"), help="H-167 power profile, native is for timing diagnostics only")
    a = p.parse_args()
    print(json.dumps(check_bundle(a.folder, a.report_sha256.lower(), a.sha, a.dual, a.power), indent=2))
    print("Verified offline. No ADB or fastboot commands executed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError) as exc:
        sys.exit("verify-desktop: " + str(exc))
