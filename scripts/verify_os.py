"""Validate upstream configuration or inspect private inputs locally."""
import argparse
import hashlib
from pathlib import Path
import plistlib
import re
import struct
import tomllib
import zipfile

root = Path(__file__).resolve().parents[1]
profile = tomllib.loads((root / "profiles/os/ios-27.2-24B119/profile.toml").read_text())
target = profile["os"]


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def kernel_version(data):
    def header(pos):
        require(0 <= pos <= len(data) - 32, "bad Mach-O offset")
        magic, arch, sub, kind, count, length = struct.unpack_from("<6I", data, pos)
        require(magic == 0xfeedfacf and arch == 0x100000c, "not arm64 Mach-O")
        return sub, kind, count, length
    sub, kind, count, length = header(0)
    if kind == 12:  # MH_FILESET may have an outer CPU subtype different from its kernel
        at, stop = 32, 32 + length
        require(stop <= len(data) and count <= length // 8, "invalid fileset commands")
        kernels = []
        for _ in range(count):
            require(at + 8 <= stop, "truncated command")
            cmd, n = struct.unpack_from("<II", data, at)
            require(8 <= n <= stop-at, "invalid command size")
            if cmd == 0x80000035:
                require(n >= 32, "short LC_FILESET_ENTRY")
                offset, name = struct.unpack_from("<QI", data, at+16)
                require(32 <= name < n, "invalid member name")
                if data[at+name:at+n].split(b"\0")[0] == b"com.apple.kernel":
                    kernels.append(header(offset))
            at += n
        require(len(kernels) == 1 and at == stop, "missing or ambiguous com.apple.kernel")
        sub, kind, _, _ = kernels[0]
    require(kind == 2 and sub & 0xffffff == 2, "expected arm64e executable")
    stamp = re.search(rb"Darwin Kernel Version ([0-9.]+):[^\x00]{1,500}?xnu-([0-9.~]+)", data)
    require(stamp, "kernel version unconfirmed")
    return tuple(s.decode("ascii") for s in stamp.groups())


def inputs(read, kernel):
    def check(key, raw):
        require(hashlib.sha256(raw).hexdigest() == profile["sha256"][key], "unexpected " + key)
        return raw
    manifest, system, restore = [
        plistlib.loads(check(key, read(path))) for key, path in
        (("manifest", "BuildManifest.plist"), ("system", "SystemVersion.plist"), ("restore", "Restore.plist"))]
    for data in (manifest, system, restore):
        require(data["ProductBuildVersion"] == target["build"] and
                data["ProductVersion"] == target["product_version"], "system version mismatch")
    require(target["model"] in manifest["SupportedProductTypes"], "model absent")
    row = next(r for r in restore["DeviceMap"] if r["BoardConfig"] == target["device_class"])
    matches = [i for i in manifest["BuildIdentities"] if i["Info"]["DeviceClass"] == target["device_class"]
               and int(i["ApBoardID"], 16) == row["BDID"] and int(i["ApChipID"], 16) == row["CPID"]
               and i["Manifest"]["KernelCache"]["Info"]["Path"] == target["kernel_member"]]
    require(matches, "no matching restore identity")
    for key, name in (("kernelcache", "KernelCache"), ("tree", "DeviceTree")):
        entry = matches[0]["Manifest"][name]
        raw = check(key, read(entry["Info"]["Path"]))
        require(hashlib.sha384(raw).digest() == entry["Digest"], name + " digest mismatch")
    versions = kernel_version(check("macho", kernel.read_bytes()))
    require(versions == (target["darwin"], target["apple_xnu"]), "version mismatch")
    print(target["model"], target["device_class"], target["build"], "arm64e", *versions)
    print("Apple release verified. Native ABI compatibility with the port is unverified.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ipsw", type=Path, help="private IPSW or directory of selected members")
    ap.add_argument("--kernel", type=Path, help="unpacked kernel fileset")
    ap.add_argument("--require-native", action="store_true")
    a = ap.parse_args()
    k = root / "upstream/kernel"
    require((k / "build.config.darwin27").is_file(), "missing Darwin profile")
    require(target["build"] + ")" in (k / "darwin/userland/inj26.sh").read_text(), "missing selector")
    require("UPSTREAM_TAG=xnu-" + target["xnu_port"] in (k / "kernel/UPSTREAM").read_text(),
            "unknown port release")
    require((k / "arch/arm64/boot/build.sh").is_file(), "missing loader")
    if not a.ipsw and not a.kernel:
        print("Source profile only. No private Apple inputs checked.")
    elif a.ipsw and a.kernel:
        if a.ipsw.is_dir():
            inputs(lambda name: (a.ipsw / name).read_bytes(), a.kernel)
        else:
            with zipfile.ZipFile(a.ipsw) as archive:
                def fetch(path):
                    require(archive.getinfo(path).file_size <= 64 << 20, "member too large")
                    return archive.read(path)
                inputs(fetch, a.kernel)
    else:
        ap.error("provide --ipsw and --kernel together")
    if a.require_native:
        require(a.ipsw and target["apple_xnu"].split("~")[0] == target["xnu_port"],
                "native kernel release does not match the port queue")


if __name__ == "__main__":
    main()
