"""Check tracked sources or all reachable public Git blobs without printing matches."""
import re
import subprocess
import sys
from pathlib import Path

deny = re.compile(r"(?i)(?:^|/)(?:\.env|private|logs|kernelcache[^/]*|BuildManifest\.plist|SystemVersion\.plist)(?:/|$)|\.(?:bin|mbn|tlv|elf|ipsw|im4[pm]|ipa|img|dtbo?|dmg|apfs|zip|o|a|dylib|macho|efi|fd|fw|key|pem|p12|log|pcap|pyc|jpg|exe|dll)$")
# Inherited display comment removed from HEAD. Always block it for new trees.
panel = re.compile(rb"(?i)\b(?:panel_cell_id|cell id)[ :=]+[a-z0-9]{9,}")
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
    subprocess.run([sys.executable, str(Path(__file__).resolve())], check=True)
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
    if panel.search(blob):
        if history and oid in ("3997b5b2bc42d1b7834ebc434c748636bcc3d6de",
                               "2c5732bfe0ef3b3cda965450b39d91d6670135cf"):
            print("Known historical panel metadata (original board.dts or first licensing note). "
                  "See docs/migration/licenses.md")
        else:
            bad.add(name + " panel metadata")
    for index, rule in enumerate(rules):
        if rule.search(blob):
            bad.add(name + " rule " + str(index + 1))
proc.stdin.close()
if proc.wait() or bad:
    raise SystemExit("Review before publishing\n" + "\n".join(sorted(bad)))
print("Public input scan passed", len(paths), "objects")
