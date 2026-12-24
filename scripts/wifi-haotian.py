#!/usr/bin/env python3
"""Cross-check a local haotian FDT with read-only Android PCI and MHI metadata."""
import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "uefi/repo/boot/opencore"))
from Library.OcDeviceTreeLib import parse_dtb

RC = "/soc/pcie@1c00000"
EP = RC + "/pcie0_rp/cnss_pci0"
BDF = "0000:01:00.0"
PCI = "/sys/bus/pci/devices/" + BDF
MHI = "/sys/bus/mhi/devices/mhi_110e_00.01.00_IPCR"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def board(blob):
    root = parse_dtb(blob)
    nodes = dict(root.walk())
    handles = {n.cell("phandle"): n for n in nodes.values() if "phandle" in n.props}
    rc = nodes[RC]
    radio = nodes["/soc/qcom,cnss-peach@b0000000"]
    require("qcom,cnss-peach" in radio.compatible() and EP in nodes and
            "qcom,pci-msm" in rc.compatible(), "missing haotian RC or endpoint")
    require(radio.cells("supported-ids") == [0x110e] and
            radio.cell("qcom,wlan-rc-num") == rc.cell("linux,pci-domain") == 0, "wrong radio or domain")
    for node in (rc, nodes[EP], radio):
        require(node.string("status", "okay") in ("okay", "ok"), "disabled node")
    soc = nodes["/soc"]
    regions = dict(zip(rc.strings("reg-names"), rc.regs(soc.cell("#address-cells"), soc.cell("#size-cells")), strict=True))
    require(regions["parf"][0] == 0x1c00000 and regions["phy"][0] == 0x1c06000, "unexpected RC map")
    pins = {}
    for node, keys in [(rc, ("perst-gpio", "wake-gpio")),
                       (radio, ("wlan-en-gpio", "wlan-host-sol-gpio", "wlan-dev-sol-gpio",
                                "qcom,sw-ctrl-gpio", "qcom,wlan-sw-ctrl-gpio"))]:
        for key in keys:
            ph, num, flags = node.cells(key)
            require("qcom,sun-tlmm" in handles[ph].compatible(), "unresolved TLMM")
            pins[key] = [num, flags]
    require(pins["wlan-en-gpio"][0] == 16, "WLAN_EN mismatch")
    supplies = {k: handles[n.cell(k)].string("regulator-name") for n in (rc, radio)
                for k in n.props if k.endswith("-supply")}
    require(len(supplies) == 8 and all(supplies.values()), "incomplete regulators")
    return dict(dtb_sha256=hashlib.sha256(blob).hexdigest(), regions=regions, pins=pins, supplies=supplies,
                clkreq=rc.cell("qcom,pcie-clkreq-pin"), clocks=rc.strings("clock-names"),
                aux_clk_raw=rc.cell("qcom,aux-clk-freq"), resets=rc.cells("resets"),
                reset_names=rc.strings("reset-names"), iommu_map=rc.cells("iommu-map"), msi_map=rc.cells("msi-map"),
                phy_sequence_sha256=hashlib.sha256(rc.props["qcom,phy-sequence"]).hexdigest(),
                phy_cells=len(rc.cells("qcom,phy-sequence")))


def android(serial):
    def read(*words):
        return subprocess.check_output(["adb", "-s", serial, "shell", *words], timeout=10, text=True).strip()

    require(re.fullmatch(r"[a-zA-Z0-9._-]+", serial) and serial != "TEST_UEFI_ID", "use Android ADB")
    require(read("getprop", "ro.product.device") == "haotian" and
            read("getprop", "sys.boot_completed") == "1", "need booted haotian")
    return dict(pci=read("cat", PCI + "/uevent"), ipcr=read("cat", MHI + "/uevent"),
                revision=read("cat", PCI + "/revision"), bar0=read("head", "-n", "1", PCI + "/resource"),
                lspci=read("lspci", "-nn"), utc=datetime.datetime.now(datetime.timezone.utc).isoformat())


def verify(obs):
    pci, ipcr = (dict(line.split("=", 1) for line in obs[k].splitlines()) for k in ("pci", "ipcr"))
    require(pci["OF_FULLNAME"] == EP and pci["PCI_SLOT_NAME"] == BDF and pci["PCI_ID"] == "17CB:110E" and
            pci["DRIVER"] == "cnss_pci" and pci["PCI_CLASS"] == "28000", "PCI identity mismatch")
    require(ipcr["DRIVER"] == "qcom_mhi_qrtr" and ipcr["MODALIAS"] == "mhi:IPCR", "missing QRTR binding")
    require(re.search(r"^01:00\.0 .*?\[17cb:110e\]", obs["lspci"], re.I | re.M), "lspci mismatch")
    base, end, flags = (int(v, 16) for v in obs["bar0"].split())
    require(0 < base <= end and flags & 0x200, "unassigned PCI memory resource")
    return dict(android_bar0=hex(base), length=end - base + 1, xnu_link_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dtb", type=Path, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--serial", help="Android USB serial, reads metadata only")
    source.add_argument("--replay", type=Path, help="previous JSON; no ADB")
    args = parser.parse_args()
    hw = board(args.dtb.read_bytes())
    if args.replay:
        old = json.loads(args.replay.read_bytes())
        require(hw["dtb_sha256"] == old["board"]["dtb_sha256"], "different FDT")
        obs = old["observations"]
    else:
        obs = android(args.serial)
    print(json.dumps(dict(board=hw, observations=obs, result=verify(obs)), indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"wifi-haotian: {exc}")
