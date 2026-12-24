"""Read a previously recorded haotian register transcript offline. No ADB access."""
import argparse
import json
from pathlib import Path
import re

items = [
    ('0xc400000', '4', 'SPMI arbiter core: VERSION 0x70020000 (v7), FEATURES 0x80060380 (896 APIDs)'),
    ('0xc440000', '8', 'SPMI observer channel base'),
    ('0xc445160', '8', 'SPMI observer channel APID 651 (offset 0x20*651)'),
    ('0xc78b000', '8', 'SPMI read/write channel APID 651 (offset 0x1000*651)'),
    ('0xc42d000', '4', 'SPMI cnfg (owner table at cnfg+4*apid)'),
    ('0x88e3054', '2', 'M31 COMMON0 = 0x6b6b6b6b (byte replicated; &0x77 = 0x63), CFG1'),
    ('0x88e3064', '1', 'M31 HS_PHY_CTRL2 = 0x07070707 (SUSPEND_N set, SUSPEND_N_SEL clear)'),
    ('0x139004', '2', 'USB30 GDSCR 0xfa22f800 (SW_COLLAPSE=0, RETAIN_FF=1, wait 0x22f000), CFG_GDSCR 0x04070000 (POWER_UP bit16)'),
    ('0x139030', '2', 'USB30 master RCG CMD=0, CFG=0x105 (200 MHz)'),
    ('0x112000', '1', 'GCC QUSB2PHY_PRIM_BCR bit0=0 (reset released)'),
    ('0xf206008', '1', 'TCSRCC USB2 reference clock gate = 1'),
    ('0xa6f8808', '1', 'DWC3 QSCRATCH GENERAL_CFG = 0x0000000d (UTMI_CLK_SEL bit0, PHYSTATUS_SW bit3, UTMI_CLK_DIS bit8 clear)'),
    ('0xa6f8830', '1', 'DWC3 QSCRATCH SS_PHY_CTRL = 0x01000000 (LANE0_PWR_PRESENT)'),
    ('0xa6f8810', '1', 'DWC3 QSCRATCH HS_PHY_CTRL = 0x10100000 (OTG_VBUS_VALID bit20, SW_SESSVLD_SEL bit28)'),
]

def summarize(raw):
    commands = set(re.findall(r"(?im)^\$ adb shell peek (0x[0-9a-f]+) (\d+)\s", raw))
    return [{"address": addr, "count": count, "historical_note": note,
             "command_present": (addr, count) in commands} for addr, count, note in items]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", required=True, type=Path)
    args = cli.parse_args()
    print(json.dumps(summarize(args.input.read_text(encoding="utf8", errors="replace")), indent=2))
