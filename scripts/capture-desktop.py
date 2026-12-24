#!/usr/bin/env python3
"""Capture independent snapshots from haotian's resident UEFI ADB, or inspect one local log."""
import argparse
import datetime
import hashlib
import json
import re
import statistics
import subprocess
import time
from pathlib import Path

import os
SERIAL = os.environ.get("HAOTIAN_UEFI_ADB_ID", "")
LIVE = "== KERNEL LOG (the kernel is still running) =="
SUBMIT = re.compile(r"HakiosGPU: sample submit index=(\d+) pid=(\d+) client=(.{1,63}?) prio=(\d+) fence=(\d+) ibs=(\d+)")
DONE = re.compile(r"HakiosGPU: sample done index=(\d+) fence=(\d+)")
FAULTS = {
    "ufs_handoff": r"UTRL(?:B)?A=0:bd000000|ufs_sm8750: .*stage2.*(?:refus|fail)",
    "identity": r"failed to query hardware target",
    "pid1": r"initproc failed to start|pid 1 exited",
    "panic": r"panic\(cpu|panic\(caller|Kernel panic",
    "gpu": r"adreno8: HWSCHED fault|HakiosGPU: .*hung|GPU PAGE FAULT",
    "loader": r"the kernel describes its log in sizes no log has",
    "activation": r"mobileactivationd.*signal 5\b",
}


def load_summary(kernel):
    """Use one snapshot, after boot grace. No inference about idle, energy or FPS."""
    rows = []
    traps = []
    ready = False
    seen = set()
    for line in kernel.splitlines():
        diag = re.search(r"diag: t=(\d+)s temp=([\d.]+) C .*?swap=(\d+) grace=(\d+)s .*?scmi1=\d+/\d+\(cap=\d+,busy=(\d+)%\)", line)
        if diag:
            second, temp, swap, grace, busy = diag.groups()
            ready = grace == "0"
            if ready and second not in seen:
                seen.add(second)
                rows.append((int(second), float(temp), int(swap), int(busy)))
        elif ready and (trap := re.search(r"timer reads trapped: (\d+)/s", line)):
            traps.append(int(trap[1]))
    if not rows or any(b[0] <= a[0] or b[2] < a[2] for a, b in zip(rows, rows[1:])):
        return None
    return dict(start_s=rows[0][0], end_s=rows[-1][0], readings=len(rows),
                swap_delta=rows[-1][2] - rows[0][2], max_temp_c=max(r[1] for r in rows),
                median_busy_pct=statistics.median(r[3] for r in rows),
                timer_readings=len(traps), median_traps_s=statistics.median(traps) if traps else None)


def inspect(raw):
    # Windows PowerShell redirection can turn legacy snapshots into UTF-16.
    codec = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    text = raw.decode(codec, "replace").replace("\r", "")
    live = LIVE in text
    kernel = text.rsplit(LIVE, 1)[-1]
    ambiguous = text.count(LIVE) > 1 or kernel.count("Darwin Kernel Version ") > 1
    samples, collisions = {}, set()
    for line in kernel.splitlines():
        match = SUBMIT.search(line)
        if match:
            index, pid, client, prio, fence, ibs = match.groups()
            key = (int(index), int(fence))
            if key in samples:
                collisions.add(key)
            if int(index) < 64 and int(fence) and int(ibs):
                samples[key] = dict(index=int(index), pid=int(pid), client=client, priority=int(prio),
                                    fence=int(fence), ibs=int(ibs), completed=False)
        elif match := DONE.search(line):
            key = tuple(map(int, match.groups()))
            if key in samples and key not in collisions:
                samples[key]["completed"] = True
    paired = [v for k, v in samples.items() if k not in collisions and v["completed"] and not ambiguous]
    services = {p: sorted(set(map(int, re.findall(r"\b" + p + r"\[(\d+)\]", kernel))))
                for p in ("backboardd", "PosterBoard", "SpringBoard")}
    frames = re.findall(r"\bfps: [\d.]+: (\d+) frames, ([\d.]+) a second while moving", kernel)
    return dict(sha256=hashlib.sha256(raw).hexdigest(), size=len(raw), live_header=live,
                multiple_boot_markers=ambiguous, duplicate_samples=len(collisions),
                identity=re.findall(r"identity: from the payload \((t\d+), 1206x2622\)", text),
                ignition_blob_warning="ignition blob not available" in kernel,
                root_read_only=bool(re.search(r"\[\s*ok\s*\] mount the Darwin volume read only", kernel)),
                audio=dict(adsp="SM8750 LPASS ADSP READY" in kernel,
                           spf="SPF audio framework READY" in kernel,
                           graph="AudioReach SG_PLAY + SG_SPEAKER RUNNING" in kernel,
                           pll=sorted(set(re.findall(r"cs35l43-spk: .*?(bottom|top): .*PLL LOCKED", kernel))),
                           starts=kernel.count("audio8750: speakers ON"),
                           idle=kernel.count("audio8750: speakers OFF (idle)")),
                after_grace=load_summary(kernel) if not ambiguous else None,
                annibale_clients=sorted(set(re.findall(r"annibalemetal\[([\w.-]+ \d+)\]", kernel))),
                ignition="ignition sequence complete" in kernel,
                services=services, plugin=re.findall(r"IOAcceleratorES: metal=(\d+): Metal's plug-in is (\S+)", kernel),
                gpu_start=re.findall(r"adreno8: step (13|14): starting HakiosGPU", kernel),
                hwsched=re.findall(r"Adreno 830 rings=(\d+) preempt=(\d+) ifpc=(\d+) cb3=(\d+)", kernel),
                raw_init="RAW131 CP_INIT ACKed & IDLE!" in kernel,
                sample_count=len(samples), observed_waits=paired,
                desktop_waits=[v for v in paired if v["pid"] in services.get(v["client"], ())],
                fps_intervals=len(frames), last_fps=frames[-1][1] if frames else None,
                touches={k: kernel.count("hakios26: input: " + k) for k in ("DOWN", "UP")},
                diag=re.findall(r"diag: t=(\d+)s temp=(\S+) C step=\d+/\d+ gpu=(\d+) swap=(\d+)", kernel)[-1:],
                warnings=[key for key, pattern in FAULTS.items() if re.search(pattern, text, re.I)])


def adb(*args):
    return subprocess.run(["adb", *args], check=True, stdout=subprocess.PIPE, timeout=25).stdout


def snapshot():
    devices = adb("devices", "-l").decode("ascii", "replace").splitlines()
    if sum(row.split()[:2] == [SERIAL, "device"] for row in devices) != 1:
        raise ValueError("UEFI device is not online. No shell command sent.")
    prefix = ("-s", SERIAL, "shell")
    if b"OpenDuet (Darwin OpenCore)" not in adb(*prefix, "info"):
        raise ValueError("unexpected loader info; refusing log request")
    data = adb(*prefix, "log")
    if not data.strip():
        raise ValueError("empty loader log")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="one offline snapshot; never runs adb")
    parser.add_argument("--out", type=Path, help="new private directory for snapshots and JSON")
    parser.add_argument("--count", default=1, type=int)
    parser.add_argument("--interval", default=10, type=int, help="seconds between reads")
    args = parser.parse_args()
    if not 1 <= args.count <= 120 or not 2 <= args.interval <= 3600 or (args.input and args.count != 1):
        parser.error("count 1..120 (offline 1), interval 2..3600")
    if not args.input and not args.out:
        parser.error("live capture requires --out")
    if args.out and args.out.exists():
        parser.error("refusing to overwrite capture directory")
    for i in range(args.count):
        if i:
            time.sleep(args.interval)
        raw = args.input.read_bytes() if args.input else snapshot()
        report = inspect(raw)
        report["collected_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        result = json.dumps(report, ensure_ascii=True, sort_keys=True)
        if args.out:
            if not i:
                args.out.mkdir(parents=True, exist_ok=False)
            filename = args.out / f"snapshot-{i:03}"
            filename.with_suffix(".log").write_bytes(raw)
            filename.with_suffix(".json").write_bytes((result + "\n").encode())
        print(result, flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(str(exc))
