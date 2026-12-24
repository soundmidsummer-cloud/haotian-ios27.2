"""Fail closed on checkout or macOS toolchain drift. Run from the device repository."""
import argparse
import configparser
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


def output(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def require(label, actual, expected):
    print(f"{label}: {actual}", flush=True)
    if actual != expected:
        raise SystemExit(f"{label} mismatch: expected {expected}, found {actual}")


def check_sources(job):
    lock = configparser.ConfigParser(interpolation=None)
    lock.read("upstream.lock", encoding="utf-8")
    require("device HEAD", output("git", "rev-parse", "HEAD"), os.environ["GITHUB_SHA"])
    require("XNULoader pin", lock["xnuloader"]["sha"], lock["kernel"]["sha"])
    for section in ("kernel", "bootloader", "uefi"):
        repo = os.environ[section.upper() + "_REPOSITORY"]
        sha = os.environ[section.upper() + "_SHA"]
        require(section + " repo", "https://github.com/" + repo + ".git", lock[section]["repo"])
        require(section + " pin", sha, lock[section]["sha"])
        if section != "uefi" or job == "uefi":
            require(section + " HEAD", output("git", "-C", "upstream/" + section, "rev-parse", "HEAD"), sha)


# Xcode / SDK / LLVM match the previous build recorded in docs/BUILD_INTEGRITY.md.
# Check resolved binaries, not just formula names. Bump only after reviewing a new image.
LLVM = {"clang": "23.1.7", "ld.lld": "23.1.7", "lld-link": "23.1.7", "llvm-objdump": "23.1.7"}
TOOLS = {
    "uefi": {**LLVM, "gpatch": "2.8.1"},
    "xnuloader": LLVM,
    "xnu": {**LLVM, "gawk": "5.4.2", "autoconf": "2.73", "automake": "1.20", "xz": "5.8.5"},
    "boot-payload": {"qemu-system-aarch64": "11.2.0"},
}


def check_tools(job):
    require("Xcode", output("xcodebuild", "-version"), "Xcode 16.4\nBuild version 16F6")
    require("iPhoneOS", output("xcrun", "--sdk", "iphoneos", "--show-sdk-version"), "18.5")
    print(output("xcrun", "--sdk", "iphoneos", "clang", "--version"))
    for tool, expected in {"python3": "3.12.16", **TOOLS[job]}.items():
        banner = output(tool, "--version")
        first = re.search(r"\b\d+(?:\.\d+)+\b", banner)
        require(tool, first.group() if first else banner, expected)


def stage_adb(src, dest):
    """Keep legacy find -name loader.efi consumers on the stable XNULoader."""
    dest.mkdir()
    source = src / "loader.efi"
    report = json.loads((src / "loader.build.json").read_text())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    require("ADB binary", report["output"]["sha256"], digest)
    require("ADB sidecar", (src / "loader.sha256").read_text().strip(), f"{digest}  loader.efi")
    require("ADB patch", report["patch"]["sha256"],
            hashlib.sha256(Path("boot/uefi-loader/haotian-multicore.patch").read_bytes()).hexdigest())
    require("ADB origin", report["upstream"]["sha"], os.environ["UEFI_SHA"])
    report["output"].update(file="loader-adb.efi", original_file="loader.efi")
    shutil.copyfile(source, dest / "loader-adb.efi")
    (dest / "loader-adb.sha256").write_text(f"{digest}  loader-adb.efi\n", encoding="ascii")
    (dest / "loader-adb.build.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def check_loaders(root):
    for path, module, pin in (("loader", "xnuloader", "KERNEL_SHA"),
                              ("adb-loader/loader-adb", "uefi-loader", "UEFI_SHA")):
        base = root / path
        data = base.with_suffix(".efi").read_bytes()
        record = json.loads(base.with_suffix(".build.json").read_text())
        digest = hashlib.sha256(data).hexdigest()
        require(path + " role", record["module"], module)
        require(path + " pin", record["upstream"]["sha"], os.environ[pin])
        require(path + " file", record["output"]["file"], base.name + ".efi")
        require(path + " sha", record["output"]["sha256"], digest)
        require(path + " hash file", base.with_suffix(".sha256").read_text().strip(),
                f"{digest}  {base.name}.efi")
        require(path + " ADB marker", b"adb: connected" in data, module == "uefi-loader")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("sources", "tools", "stage-adb", "loaders"))
    check = parser.parse_args().check
    if check == "sources":
        check_sources(os.environ["GITHUB_JOB"])
    elif check == "tools":
        check_tools(os.environ["GITHUB_JOB"])
    elif check == "stage-adb":
        stage_adb(Path(os.environ["RUNNER_TEMP"]) / "adb-out",
                  Path(os.environ["GITHUB_WORKSPACE"]) / "out-artifacts/adb-loader")
    else:
        check_loaders(Path(os.environ["GITHUB_WORKSPACE"]) / "out-artifacts")
