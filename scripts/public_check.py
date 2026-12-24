"""Check tracked sources or all reachable public Git blobs without printing matches."""
import re
import subprocess
import sys
from pathlib import Path

deny = re.compile(r"(?i)(?:^|/)(?:\.env|private|logs|kernelcache[^/]*|BuildManifest\.plist|SystemVersion\.plist)(?:/|$)|\.(?:bin|mbn|tlv|elf|ipsw|im4[p|m]|ipa|img|dtbo?|dmg|apfs|zip|o|a|dylib|macho|efi|fd|fw|key|pem|p12|log|pcap|pyc|jpg|exe|dll)$")
patterns = [
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"\b(?:gh[pousr]_[a-zA-Z0-9]{28,}|github_pat_[a-zA-Z0-9_]{30,})",
    rb"(?i)\b(?:[a-f0-9]{2}:){5}[a-f0-9]{2}\b",
    rb"(?i)\b(?:imei|imsi|iccid|serialno|androidboot\.serialno)\s*[:=]\s*[\w-]{9,}",
    rb"(?i)\b(?:wifi_password|wifi_pass|psk)\s*=\s*['\"][^'\"\r\n]{8,}['\"]",
    rb"(?i)https?://[a-z0-9._-]+:[^/\s]+@",
]
rules = [re.compile(p) for p in patterns]
bad = set()
paths = {}
history = "--history" in sys.argv
if history:
    listing = subprocess.check_output(["git", "rev-list", "--objects", "HEAD"]).decode().splitlines()
    for line in listing:
        oid, _, name = line.partition(" ")
        if name:
            paths[oid] = name
else:
    for line in subprocess.check_output(["git", "ls-files", "-s"]).decode().splitlines():
        meta, name = line.split("\t", 1)
        if deny.search(name):
            bad.add(name)
        paths[meta.split()[1]] = name
proc = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for oid, name in paths.items():
    proc.stdin.write((oid + "\n").encode())
    proc.stdin.flush()
    _, kind, size = proc.stdout.readline().split()
    blob = proc.stdout.read(int(size))
    proc.stdout.read(1)
    if kind != b"blob":
        continue
    if deny.search(name):
        bad.add(name)
    if b"\0" in blob:
        if not (name.startswith("uefi/repo/boot/opencore/") and name.endswith(".png")
                and blob.startswith(b"\x89PNG")):
            bad.add(name)
        continue
    for index, rule in enumerate(rules):
        if rule.search(blob):
            bad.add(name + " rule " + str(index + 1))
proc.stdin.close()
if proc.wait() or bad:
    raise SystemExit("Review before publishing\n" + "\n".join(sorted(bad)))
print("Public input scan passed", len(paths), "objects")
