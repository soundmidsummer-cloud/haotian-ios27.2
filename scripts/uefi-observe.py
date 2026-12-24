"""Offline, allowlisted evidence from a single haotian OpenDuet USB log."""
import argparse
import hashlib
import json
from pathlib import Path
import re

RESOURCE = re.compile(r"RPMh LDO on, resource address 0x([0-9a-f]+)\b", re.I)
EXPECTED = [0x40c00, 0x41300, 0x43000, 0x44000, 0x43200]
MARKERS = (
    ("controller", r"an SM8750 DWC3 controller at 0x0*a600000\b"),
    ("supply", r"powering the USB LDOs over RPMh"),
    ("inherited_repeater", r"repeater already enabled and OK.*EN_CTL1\|STATUS 0x0*8080\b"),
    ("phy", r"M31 eUSB2 PHY initialized"),
    ("wrapper", r"PHY, clocks and wrapper up: device mode may start"),
    ("host", r"adb: a computer, version \d+"),
)


def observe(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16", "replace")
    else:
        text = raw.decode("utf-8-sig", "replace")
    points = [re.search(pattern, text) for _, pattern in MARKERS]
    fields = {name: bool(item) for (name, _), item in zip(MARKERS, points)}
    votes = list(RESOURCE.finditer(text))
    ordered = all(points) and all(a.end() <= b.start() for a, b in zip(points, points[1:]))
    sequence = (len(votes) == 5 and all(len(v[1]) <= 16 for v in votes)
                and [int(v[1], 16) for v in votes] == EXPECTED)
    single = len(re.findall(MARKERS[0][1], text)) == 1
    warning = bool(re.search(r"(?im)^.*(?:SM8750 USB|DWC3|adb:).*(?:failed|timeout|timed out)|kernel panic|panic\(cpu", text))
    matched = (single and ordered and sequence and not warning
               and points[1].end() <= votes[0].start() < votes[-1].end() <= points[2].start())
    return dict(sha256=hashlib.sha256(raw).hexdigest(), fields=fields, ldo_votes=len(votes),
                ordered=ordered, single_controller=single, warning=warning, cold2_match=matched)


def test():
    lines = ["an SM8750 DWC3 controller at 0x0a600000", "powering the USB LDOs over RPMh",
             *(f"RPMh LDO on, resource address {addr:#x}" for addr in EXPECTED),
             "repeater already enabled and OK, EN_CTL1|STATUS 0x8080", "M31 eUSB2 PHY initialized",
             "PHY, clocks and wrapper up: device mode may start", "adb: a computer, version 1"]
    sample = "\r\n".join(lines)
    for encoding in ("utf-8", "utf-16"):
        if not observe(sample.encode(encoding))["cold2_match"]:
            raise SystemExit("valid fixture rejected")
    for case in (lines[:-1], lines * 2, lines[::-1], lines + ["SM8750 USB: timeout"],
                 [*lines[:2], lines[3], *lines[3:]], lines[:4] + lines[5:]):
        if observe("\n".join(case).encode())["cold2_match"]:
            raise SystemExit("invalid fixture accepted")
    print("OpenDuet offline evidence tests passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--input", type=Path)
    mode.add_argument("--selftest", action="store_true")
    parser.add_argument("--require-cold2", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        test()
    else:
        if args.input.stat().st_size > 64 << 20:
            parser.error("one snapshot up to 64 MiB")
        result = observe(args.input.read_bytes())
        print(json.dumps(result, indent=2))
        if args.require_cold2 and not result["cold2_match"]:
            raise SystemExit("historical sequence not confirmed")
