#!/usr/bin/env python3
"""Local, offline haotian A/B smoke images. No device I/O or partition operations."""
import argparse
from pack_boot_payload import haotian_usb_recipe, xnup_pack, xnup_parse
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
APFS = ROOT / "upstream/kernel/tools/apfs/mkapfs.py"
COMMON = ("-v console_screen=1 console_scale=2 cpus=8 rd=md0 buttons=1 rtc=1 "
          "scmi_perf_doorbell=2 thermal=2 backlight=2 touchscreen=1")
PROFILES = {"direct-13": "adreno8=13", "preempt-14": "adreno8=14 adreno8_preempt=1"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verified_inputs(art, fw, expected, adb_dir=None, adb_sha=None):
    manifest = (art / "build-manifest.json").read_bytes()
    m = json.loads(manifest)
    b = m["build"]
    require(m["git"]["head"] == expected and re.fullmatch("[a-f0-9]{40}", expected)
            and b["ok"] is True and b["xnu_arch"] == "arm64e", "need matching arm64e artifact")
    require(sha((ROOT / "upstream.lock").read_bytes()) == m["upstream_lock"]["sha256"],
            "different upstream.lock")
    for group in ("kernel", "bootloader"):
        head = subprocess.check_output(["git", "-C", str(ROOT/"upstream"/group),
                                        "rev-parse", "HEAD"], text=True).strip()
        require(head == m["upstream_lock"]["entries"][group]["sha"], "upstream revision mismatch")
    bins = {}
    loader = "adb-loader/loader-adb.efi"
    files = ["mach.development.bcm2837", "OpenDuet.fd", "launchd", "gpu_check", "gpu_render"]
    if adb_dir:
        require(re.fullmatch("[0-9a-f]{64}", adb_sha or ""), "supply trusted --adb-sha256")
        module = runpy.run_path(str(ROOT / "scripts/pack-adb-metal.py"))["module"]
        bins[loader] = module(adb_dir / "loader.efi", True, {})
        require(sha(bins[loader]) == adb_sha, "ADB loader mismatch")
    else:
        require(adb_sha is None, "--adb-sha256 requires --adb-dir")
        require(loader in b["artifact_file_sha256"], "current CI requires --adb-dir and --adb-sha256")
        files.append(loader)
    for name in files:
        data = (art / name).read_bytes()
        require(sha(data) == b["artifact_file_sha256"][name]["sha256"], "bad " + name)
        bins[name] = data
    spec = (ROOT / "proprietary-files.txt").read_text(encoding="utf-8")
    blobs = {}
    for row in spec.splitlines():
        if not row.startswith("gpu "):
            continue
        _, name, length, digest = row.split()
        require(re.fullmatch(r"gen80000_[a-z]+\.[a-z]+", name) and name not in blobs
                and not (fw / name).is_symlink(), "invalid firmware name")
        data = (fw / name).read_bytes()
        require(len(data) == int(length) and sha(data) == digest, "bad firmware " + name)
        blobs[name] = data
    require(len(blobs) == 4, "missing firmware pins")
    return m, sha(manifest), bins, blobs


def make_root(bins, blobs):
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        root = base / "root"
        for folder in ("sbin", "etc/opencore", "dev", "mnt", "tmp", "fw-gpu"):
            (root / folder).mkdir(parents=True)
        for exe in ("launchd", "gpu_check", "gpu_render"):
            (root / "sbin" / exe).write_bytes(bins[exe])
        for name, data in blobs.items():
            (root / "fw-gpu" / name).write_bytes(data)
        (root / "etc/opencore/picker").write_bytes(b"0 0 0\n")
        (root / "etc/opencore/screen").write_bytes(b"90 100\n")
        (root / "etc/opencore/startup").write_bytes(b"run /sbin/gpu_check\nrun /sbin/gpu_render\n")
        modes = []
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root).as_posix()
            mode = "040755" if path.is_dir() else ("0100755" if rel.startswith("sbin/") else "0100644")
            modes.append(f"{mode}\t0\t0\t{rel}\n")
        (base / "manifest").write_bytes("".join(modes).encode())
        subprocess.run([sys.executable, "-B", str(APFS), "-o", "root.img",
                        "Root=root,manifest=manifest"], cwd=base, check=True)
        subprocess.run([sys.executable, "-B", str(ROOT/"tools/phase8/audit.py"),
                        "--apfs", "root.img"], cwd=base, check=True)
        return (base / "root.img").read_bytes()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--artifact-dir", required=True, type=Path)
    cli.add_argument("--fw-dir", required=True, type=Path)
    cli.add_argument("--adb-dir", type=Path, help="verified standalone resident Loader directory")
    cli.add_argument("--adb-sha256", help="trusted SHA256 of the standalone loader.efi")
    cli.add_argument("--sha", required=True)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    if args.out.exists():
        sys.exit("refusing to overwrite an existing directory")
    require(args.out.resolve().is_relative_to((ROOT / "private").resolve())
            or not args.out.resolve().is_relative_to(ROOT), "use private/ or a directory outside the repo")
    m, digest, bins, blobs = verified_inputs(args.artifact_dir, args.fw_dir, args.sha,
                                             args.adb_dir, args.adb_sha256)
    root = make_root(bins, blobs)
    recipe = haotian_usb_recipe()
    images = {}
    cmdlines = {}
    for profile, opts in PROFILES.items():
        cmdlines[profile] = COMMON + " " + opts
        items = [("loader.efi", bins["adb-loader/loader-adb.efi"]), ("kernel", bins["mach.development.bcm2837"]),
                 ("ramdisk", root), ("usb-driver", recipe)]
        payload = xnup_pack(items, cmdlines[profile])
        require(len(payload) <= 0x04000000 - 0x1000, "payload exceeds haotian window")
        require(xnup_parse(payload) == items + [("cmdline", cmdlines[profile].encode() + bytes(1))],
                "bad XNUP roundtrip")
        images[profile + ".xnup"] = payload
    record = dict(sha=args.sha, run=m["build"]["ci_run_id"], manifest=digest, usb_recipe=sha(recipe),
                  inputs={n: sha(d) for n, d in {**bins, **blobs}.items()},
                  cmdlines=cmdlines, root_sha256=sha(root), packer=sha(Path(__file__).read_bytes()))
    images["inputs.json"] = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    args.out.mkdir(parents=True)
    sums = ""
    for name, data in images.items():
        (args.out / name).write_bytes(data)
        sums += f"{sha(data)}  {name}\n"
    (args.out / "SHA256SUMS").write_bytes(sums.encode())
    print(sums)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"pack-gpu-ab: {exc}")
