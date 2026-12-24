"""Validate upstream configuration or inspect private inputs locally."""
import argparse
from pathlib import Path
import plistlib
import re
import struct
import tomllib
import zipfile

root = Path(__file__).resolve().parents[1]
target = tomllib.loads((root / "profiles/os/ios-27.2-24B119/profile.toml").read_text())["os"]


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def check_inputs(manifest, system, kernel, model):
    for record, name in ((manifest, "BuildManifest"), (system, "SystemVersion")):
        for key, expected in (("ProductBuildVersion", target["build"]),
                              ("ProductVersion", target["product_version"])):
            require(record.get(key) == expected, f"{name} {key} mismatch")
    require(model in manifest.get("SupportedProductTypes", []), "model absent from BuildManifest")
    identities = manifest.get("BuildIdentities", [])
    require(any("KernelCache" in i.get("Manifest", {}) for i in identities), "missing KernelCache entry")
    require(len(kernel) >= 32, "short kernel")
    magic, arch, subtype = struct.unpack_from("<III", kernel)
    require(magic == 0xfeedfacf and arch == 0x100000c and subtype & 0xffffff == 2,
            "expected unpacked arm64e Mach-O")
    stamp = re.search(rb"Darwin Kernel Version ([0-9.]+):[^\x00]{1,500}?xnu-([0-9.]+)", kernel)
    require(stamp, "Darwin/XNU version not established")
    darwin, xnu = [s.decode() for s in stamp.groups()]
    print("Product and build match", model, "arm64e", "Darwin", darwin, "XNU", xnu)
    require(xnu == target["xnu_port"], "kernel differs from the port ABI; do not replay this queue")
    print("Metadata only. Verify identity linkage, loader and user ABI separately.")


def main():
    ap = argparse.ArgumentParser()
    for name in ("ipsw", "system", "kernel"):
        ap.add_argument("--" + name, type=Path)
    ap.add_argument("--model", default=target["candidate"])
    a = ap.parse_args()
    k = root / "upstream/kernel"
    require((k / "build.config.darwin27").is_file(), "missing Darwin build profile")
    require(target["build"] + ")" in (k / "darwin/userland/inj26.sh").read_text(), "missing build selector")
    require(target["xnu_port"] in (k / "build.config.common").read_text(), "unrecognized XNU source")
    require((k / "arch/arm64/boot/build.sh").is_file(), "loader source absent")
    if not (a.ipsw or a.system or a.kernel):
        print("Source configuration only. No IPSW, kernel ABI or product identity verified.")
        return
    require(a.ipsw and a.system and a.kernel, "provide --ipsw --system --kernel together")
    with zipfile.ZipFile(a.ipsw) as archive:
        info = archive.getinfo("BuildManifest.plist")
        require(info.file_size < 64*1024*1024, "manifest too large")
        manifest = plistlib.loads(archive.read(info))
    check_inputs(manifest, plistlib.loads(a.system.read_bytes()), a.kernel.read_bytes(), a.model)


if __name__ == "__main__":
    main()
