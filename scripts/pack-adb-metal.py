#!/usr/bin/env python3
"""Build haotian's RAM-only ADB resident image and optional Phase 8 XNUP locally."""
import argparse
import configparser
import gzip
import json
import os
from pathlib import Path
import plistlib
import re
import struct
import sys
import time
import zlib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "uefi/repo/boot/opencore"))
from pack_boot_payload import haotian_usb_recipe, sha256_bytes as sha
from Library import OcAvbLib as avb, OcBootImageLib as boot, OcDuetLib as duet

BASE, LIMIT = 0xB9000000, 0x04000000
FB = (0xFC800000, 1440, 3200, 1440)
CONFIG = ROOT / "private/haotian/config.plist"
# EVIDENCE_LEDGER H-157.3, local DeviceTree.d93ap.im4p extraction only.
IDNT_157 = {"bytes": 7192, "sha256": "52b8a19b5910b7f5632eb6cdf4adc294a5baba57e196288c5506cf4e93c920e4"}


# H-164: matches both the private pack record and the IDNT extracted from the tested XNUP.
IDNT_164 = {"bytes": 7468, "sha256": "591b2e0a491dcfa06260b66f663e6fde427c8dbef9b98ddf1364f870f5c5ef7e"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return {"bytes": len(data), "sha256": sha(data)}


def verify(data, expected, label):
    require(digest(data) == {k: expected[k] for k in ("bytes", "sha256")},
            f"{label}: size/SHA256 mismatch")


def module(path, is_loader, report):
    manifest = path.with_suffix(".build.json") if is_loader else path.with_name("uefi.build.json")
    raw = manifest.read_bytes()
    m = json.loads(raw)
    schema, name = (("hakios.uefi-loader-build/1", "uefi-loader") if is_loader
                    else ("hakios.uefi-build/1", "uefi-opendu"))
    lock = configparser.ConfigParser()
    lock.read(ROOT / "upstream.lock", encoding="utf-8")
    require((m["schema"], m["module"]) == (schema, name)
            and m["upstream"]["sha"] == lock["uefi"]["sha"]
            and m["output"]["file"] == path.name, f"unexpected {manifest.name}")
    blob = path.read_bytes()
    verify(blob, m["output"], path.name)
    if is_loader:
        board = m["board"]
        require((board["name"], board["soc"]) == ("haotian", "sm8750")
                and (int(board["payload_base"], 0), int(board["payload_max"], 0),
                     int(board["fb_base"], 0)) == (BASE, LIMIT, FB[0]), "wrong loader board or map")
        pe = struct.unpack_from("<I", blob, 0x3c)[0]
        require(blob[:2] == b"MZ" and blob[pe:pe + 6] == b"PE\0\0\x64\xaa"
                and b"adb: connected" in blob and b"hakios,secondary-entry" in blob
                and b"darwin,secondary-entry" not in blob, "expected haotian ADB ARM64 EFI")
        patch = ROOT / "boot/uefi-loader/haotian-multicore.patch"
        require(m["patch"]["file"] == patch.relative_to(ROOT).as_posix()
                and m["patch"]["sha256"] == sha(patch.read_bytes()), "ADB patch mismatch")
    else:
        series = sorted((ROOT / "uefi/patches").glob("*.patch"))
        require(blob[56:60] == b"ARMd" and blob[64:68] == b"ODCF" and len(blob) % 4096 == 0,
                "unexpected OpenDuet.fd")
        require(any(p.name == "0002-opendu-hand-ufs-to-the-os.patch" for p in series)
                and m["patches"] == [dict(file=p.relative_to(ROOT).as_posix(), **digest(p.read_bytes()))
                                     for p in series], "need current UEFI patch series with UFS handoff")
    report[name] = {"file": path.name, **digest(blob), "manifest_sha256": sha(raw),
                    "upstream": m["upstream"]["sha"], "patches": m.get("patches", m.get("patch"))}
    return blob


def unpack(image, offset):
    h = boot.header_of(image)
    require((h["version"], h["page"]) == (4, 4096), "expected Android v4")
    packed = image[4096:4096 + h["kernel_size"]]
    decoder = zlib.decompressobj(31)
    raw = decoder.decompress(packed, LIMIT + (4 << 20))
    require(len(packed) == h["kernel_size"] and decoder.eof and not decoder.unused_data,
            "truncated, trailing or oversized gzip member")
    cfg = duet.CONFIG.unpack_from(raw, duet.CONFIG_AT)
    require(raw[56:60] == b"ARMd" and 0 < offset < len(raw) and offset % 4096 == 0
            and cfg[:10] == (b"ODCF", 1, offset, BASE, LIMIT, *FB, 32), "unexpected OpenDuet map")
    items = boot.payload_entries(raw[offset:])
    encoded = boot.payload(items)
    duet.check_payload(encoded)
    require(encoded + bytes(-len(encoded) % 16) == raw[offset:] and len(dict(items)) == len(items),
            "noncanonical or duplicate XNUP entries")
    return raw[:offset], items


def resident(uefi, loader, recipe, epoch, report):
    # A loader and recipe only. No kernel causes loader.c to stay in ADB mode.
    items = [("loader.efi", loader), ("usb-driver", recipe)]
    payload = boot.payload(items)
    duet.check_payload(payload)
    prefix = duet.configure(uefi, FB, len(payload), payload_base=BASE, payload_max=LIMIT, epoch=epoch)
    body = prefix + payload + bytes(-len(payload) % 16)
    image = boot.android_image(gzip.compress(body, 6, mtime=0), 4, cmdline="")
    # Never inherit the historical plist's PayloadBase or header version.
    cfg = plistlib.loads(CONFIG.read_bytes())["Booter"]["Fastboot"]["Avb"]
    require(cfg["Footer"] and cfg["PartitionSize"] == 96 << 20 and not cfg["KernelCmdline"],
            "unexpected haotian AVB settings")
    result = avb.hash_footer(image, cfg["PartitionSize"], cfg["Properties"], [])
    require(avb.read_footer(result) == {"partition_size": len(result), "image_size": len(image),
            "properties": cfg["Properties"], "kernel_cmdline": []}, "AVB footer mismatch")
    require(unpack(result, len(uefi)) == (prefix, items), "resident reparse mismatch")
    report["resident_entries"] = {k: digest(v) for k, v in items}
    return result


def check_args(line, pack):
    # Only the read-only desktop profile. Unknown extras are never forwarded.
    # Reserve room in BOOT_LINE_LENGTH for run.c prefixes and adb_start's bootcpu.
    require(line.isascii() and line.isprintable() and len(line) < 1024 - 256, "invalid cmdline")
    required = {"-v": "", "cpus": "8", "rd": "md0", "ufs_probe": "4",
                "root_apfs": "ufs_darwin2", "metal": str(pack["metal_mode"]), "ignition_level": "1"}
    numeric = set(("console_screen console_scale crash_console launchd_unsecure_cache ignition_level "
                   "unentitled_ios_sim_launch scmi_perf scmi_perf_doorbell backlight thermal buttons "
                   "touchscreen siri_orb adreno8_dcvs_drain dpu_flip dpu_scale "
                   "th_trip th_clear th_critical th_period_ms cs35l43 diag diag_sec "
                   "diag_period_ms tl_console out_mb bt bt_peri").split())
    args = {}
    for token in line.split():
        key, sep, value = token.partition("=")
        require(key not in args and bool(sep) == (key != "-v"), f"bad/duplicate argument: {key}")
        require(key in required or (key in numeric and value.isdecimal())
                or token in ("exec_env=backboardd,SpringBoard:CA_DISABLE_SECURE_INDICATOR=1",
                             "pandora_tu_debug=nocb", "adreno8=13", "adreno8=14",
                             "ht_power=1", "tb24=0", "tb24=1", "park_small=0", "cputop=10", "th_boot_grace=30",
                             "th_boot_grace=90", "gpu_coherent=1", "adsp_sm8750=1", "audio_sm8750=1", "gpu_evidence=1", "adreno8_ifpc=0", "adreno8_ifpc=1",
                             "adreno8_preempt=0", "adreno8_preempt=1", "fb_console_keep=0"),
                f"refusing unsupported argument: {key}")
        args[key] = value
    require(pack["var_apfs"] == 0 and pack["fb_console_keep"] == 0 and pack["metal_mode"] in (0, 1, 2)
            and all(args.get(k) == v for k, v in required.items()), "need H-157 read-only desktop args")
    if {"ht_power", "tb24", "park_small", "cputop"} & args.keys() or args.get("th_boot_grace") == "30":
        profile = {"ht_power": "1", "park_small": "0", "cputop": "10", "th_boot_grace": "30",
                   "adreno8": "14", "adreno8_preempt": "0", "metal": "2", "thermal": "2",
                   "th_trip": "720", "th_clear": "640", "th_critical": "950", "th_period_ms": "500",
                   "scmi_perf": "2", "diag": "1", "tl_console": "0"}
        require(args.get("tb24") in ("0", "1") and all(args.get(k) == v for k, v in profile.items()),
                "incomplete H-167 power profile")
    if pack["metal_mode"]:
        require("adreno8" in args and args.get("adreno8_preempt") in ("0", "1"), "missing GPU profile")


def phase8(path, report, allow_different_head):
    meta = Path(str(path) + ".build.json").read_bytes()
    m = json.loads(meta)
    require((m["schema"], m["producer"], m["tool"]) == (1, "pack-darwin26-boot.sh", "pack_record.py"),
            "unexpected boot record")
    artifact = m["artifact"]
    head = m["repo"]["head"]
    require(re.fullmatch("[0-9a-f]{40}", head) and re.fullmatch("[0-9a-f]{40}", artifact["manifest_head"])
            and re.fullmatch("[0-9a-f]{64}", artifact["manifest_sha256"]), "missing pack/CI provenance")
    matches = head == artifact["manifest_head"]
    require(artifact["head_matches_repo"] is matches, "inconsistent CI/pack HEAD record")
    require(matches or (allow_different_head and artifact["allow_different_head"] is True),
            "CI/pack HEAD mismatch (only use --allow-different-head for offline tests)")
    report["offline_only"] = not matches
    image = path.read_bytes()
    verify(image, m["boot_img"], path.name)
    sidecar = Path(str(path) + ".sha256")
    if sidecar.exists():
        require(sidecar.read_text().split()[0] == m["boot_img"]["sha256"], "boot checksum mismatch")
    inputs = m["inputs"]
    _, items = unpack(image, inputs["open_det"]["bytes"])
    parts = dict(items)
    expected = ["loader.efi", "kernel", "ramdisk"]
    if "identity" in inputs:
        expected.append("identity")
    require(list(parts) == expected + ["cmdline"], "unexpected Phase 8 entries")
    for name in expected:
        source = {"loader.efi": "loader", "ramdisk": "root_img"}.get(name, name)
        verify(parts[name], inputs[source], name)
    require(parts["kernel"][:4] == b"\xcf\xfa\xed\xfe" and b"xnu-12377" in parts["kernel"]
            and parts["ramdisk"][32:36] == b"NXSB", "need XNU 12377 and APFS RAM disk")
    check_args(m["cmdline"], m["pack_args"])
    require(parts["cmdline"] == m["cmdline"].encode() + b"\0", "cmdline mismatch")
    if m["pack_args"]["metal_mode"]:
        require({"gen80000_" + n for n in ("aqe.fw", "sqe.fw", "gmu.bin", "zap.mbn")}
                <= m["firmware"]["files"].keys(), "missing Gen8 firmware record")
        expected_gpu = ({"AnnibaleMetal.bundle/Info.plist", "AnnibaleMetal.bundle/AnnibaleMetal",
                         "libannibaleair.dylib"} if m["pack_args"]["metal_mode"] == 2 else
                        {"HakiosMetal.bundle/" + n for n in ("Info.plist", "HakiosMetal", "libvulkan_freedreno.dylib")})
        require(expected_gpu <= m["gpu2"]["files"].keys(), "missing Metal stack record")
    report["boot"] = {**digest(image), "manifest_sha256": sha(meta), "cmdline": m["cmdline"], "repo_head": head,
                      "artifact": {k: m["artifact"].get(k) for k in ("manifest_head", "ci_run_id",
                          "manifest_sha256", "head_matches_repo", "allow_different_head")}}
    return parts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uefi", type=Path, required=True, help="OpenDuet.fd with uefi.build.json")
    parser.add_argument("--loader", type=Path, required=True, help="ADB .efi with adjacent .build.json")
    parser.add_argument("--boot", type=Path, help="pack-darwin26-boot.sh image with .build.json")
    parser.add_argument("--identity", type=Path, help="local H-157 or H-164 IDNT if absent from --boot")
    parser.add_argument("--allow-different-head", action="store_true",
                        help="offline tests only, accept a recorded CI/pack HEAD mismatch")
    parser.add_argument("--out", type=Path, required=True, help="new private local directory")
    a = parser.parse_args()
    require(not a.out.exists(), "output directory must be new")
    epoch = int(os.getenv("SOURCE_DATE_EPOCH", str(int(time.time()))))
    report = {"schema": "hakios.adb-metal/1", "epoch": epoch, "script_sha256": sha(Path(__file__).read_bytes()),
              "payload_base": hex(BASE), "payload_max": hex(LIMIT), "device_tested": False}
    uefi = module(a.uefi, False, report)
    loader = module(a.loader, True, report)
    recipe = haotian_usb_recipe()
    parts = phase8(a.boot, report, a.allow_different_head) if a.boot else {}
    identity = parts.get("identity")
    if a.identity:
        supplied = a.identity.read_bytes()
        require(identity is None or identity == supplied, "cannot replace an embedded identity")
        identity = supplied
    if identity is not None:
        require(digest(identity) in (IDNT_157, IDNT_164), "unrecognized identity")
        if b"metal=2" in parts.get("cmdline", b"").split():
            verify(identity, IDNT_164, "H-164 metal=2 identity")
        report["identity_source"] = "H-164" if digest(identity) == IDNT_164 else "H-157"
    report["missing"] = [k for k, v in (("boot", a.boot), ("identity", identity)) if v is None]
    report["ready"] = not report["missing"] and not report.get("offline_only")
    outputs = {"resident.img": resident(uefi, loader, recipe, epoch, report)}
    if not report["missing"]:
        items = [("loader.efi", loader), ("kernel", parts["kernel"]), ("ramdisk", parts["ramdisk"]),
                 ("usb-driver", recipe), ("identity", identity), ("cmdline", parts["cmdline"])]
        xnup = boot.payload(items)
        duet.check_payload(xnup)
        require(len(xnup) <= LIMIT - 4096 and boot.payload_entries(xnup) == items, "XNUP reparse mismatch")
        report["xnup_entries"] = {k: digest(v) for k, v in items}
        outputs["p8-adb.xnup"] = xnup
    report["outputs"] = {k: digest(v) for k, v in outputs.items()}
    outputs["report.json"] = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    a.out.mkdir(parents=True, exist_ok=False)
    sums = []
    for name, blob in outputs.items():
        path = a.out / name
        with path.open("xb") as f:
            f.write(blob)
        require(path.read_bytes() == blob, f"readback failed: {name}")
        sums.append(f"{sha(blob)}  {name}\n")
    (a.out / "SHA256SUMS").write_bytes("".join(sums).encode())
    print("".join(sums), end="")
    if report["missing"]:
        print("Resident only, missing " + ", ".join(report["missing"]))
    else:
        print("Local package ready" if report["ready"] else "Offline tests only: CI/pack HEAD mismatch")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, IndexError, AttributeError,
            struct.error, zlib.error) as exc:
        sys.exit(f"pack-adb-metal: {exc}")
