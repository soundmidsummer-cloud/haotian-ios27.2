"""Offline fixtures only. No ADB calls leave this process."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock, patch

cap = runpy.run_path(str(Path(__file__).with_name("capture-desktop.py")))
cap["snapshot"].__globals__["SERIAL"] = "TEST_UEFI_ID"
inspect = cap["inspect"]
snapshot = cap["snapshot"]


class Desktop(unittest.TestCase):
    def test_only_uefi(self):
        adb = Mock(return_value=b"android123 device product:haotian\nTEST_UEFI_ID offline")
        with patch.dict(snapshot.__globals__, adb=adb):
            self.assertRaises(ValueError, snapshot)
            adb.assert_called_once_with("devices", "-l")
            adb.side_effect = [b"TEST_UEFI_ID device", b"Android"]
            self.assertRaises(ValueError, snapshot)
            adb.side_effect = [b"TEST_UEFI_ID device", b"OpenDuet (Darwin OpenCore)", b"ok"]
            self.assertEqual(snapshot(), b"ok")
            adb.assert_called_with("-s", "TEST_UEFI_ID", "shell", "log")

    def test_ignition(self):
        report = inspect(b"identity: from the payload (t8150, 1206x2622)\n[ ok ] mount the Darwin volume read only\n"
                         b"ignition blob not available\ngoodbye: ignition sequence complete\n")
        self.assertTrue(report["root_read_only"] and report["ignition"])
        self.assertTrue(report["ignition_blob_warning"])
        self.assertNotIn("identity", report["warnings"])
        self.assertIn("identity", inspect(b"failed to query hardware target: 22")["warnings"])

    def test_windows_history(self):
        diag = "diag: t={}s temp=68.2 C step=1/15 gpu=607 swap={} grace={}s scmi1=7/13(cap=7,busy={}%)\n"
        data = diag.format(5, 1, 85, 100) + diag.format(95, 100, 0, 60)
        data += "timer reads trapped: 220398/s\n" + diag.format(100, 175, 0, 80)
        sample = inspect(data.encode("utf-16"))["after_grace"]
        self.assertEqual((sample["median_busy_pct"], sample["swap_delta"], sample["median_traps_s"]),
                         (70, 75, 220398))
        self.assertIsNone(inspect((data + diag.format(105, 10, 0, 40)).encode())["after_grace"])

    def test_pair(self):
        start = b"SpringBoard[30]\nHakiosGPU: sample submit index=2 pid=30 client=SpringBoard prio=1 fence=9 ibs=3\n"
        done = b"HakiosGPU: sample done index=2 fence=9\n"
        self.assertEqual(len(inspect(start + done)["desktop_waits"]), 1)
        for data in (done + start, start + start + done, start + done.replace(b"9", b"8"),
                     start.replace(b"pid=30", b"pid=40") + done,
                     start + cap["LIVE"].encode() + done, start + done + b"Darwin Kernel Version 1\nDarwin Kernel Version 2"):
            self.assertFalse(inspect(data)["desktop_waits"])


if __name__ == "__main__":
    unittest.main()
