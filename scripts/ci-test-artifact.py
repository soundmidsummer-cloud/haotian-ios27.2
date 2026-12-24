"""Offline tests for the Windows downloader. All ZIP members are synthetic."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest
import zipfile

fetch = runpy.run_path(str(Path(__file__).with_name("fetch-artifact.py")))
HEAD = "b" * 40


def sha(data):
    return hashlib.sha256(data).hexdigest()


class KernelArtifact(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "sample.zip"
        self.files = {name: name.encode() for name in fetch["REQUIRED"] | fetch["LOGS"]}
        self.files["darwin26-arm64e/init"] = b"init"
        self.files["SHA256SUMS"] = "".join(
            f"{sha(self.files[name])}  {name}\n" for name in sorted(fetch["REQUIRED"])).encode()
        self.files["darwin26-arm64e/SHA256SUMS"] = f"{sha(b'init')}  init\n".encode()

    def check(self, *, replace=None, arch="arm64e", digest=None):
        hashes = {k: {"bytes": len(v), "sha256": sha(v)} for k, v in self.files.items()}
        manifest = {"git": {"head": HEAD}, "build": {
            "ok": True, "ci_run_id": "123", "xnu_arch": "arm64e", "artifact_file_sha256": hashes}}
        with zipfile.ZipFile(self.path, "w") as archive:
            archive.writestr("build-manifest.json", json.dumps(manifest))
            for name, data in (self.files | (replace or {})).items():
                archive.writestr(name, data)
        digest = digest or "sha256:" + sha(self.path.read_bytes())
        fetch["verify_zip"](self.path, digest, 123, HEAD, arch, False, self.root / "out")

    def test_complete_archive(self):
        self.check()

    def split(self):
        for name in fetch["LOGS"]:
            del self.files[name]
        self.files.update({name: name.encode() for name in fetch["SPLIT"]})
        self.files["boot-payload/xnuloader/loader.efi"] = self.files["loader.efi"]
        self.files["boot-payload/darwin/darwin26-arm64e/init"] = b"init"
        self.files["boot-payload/MANIFEST.json"] = json.dumps({
            "ci": {"run_id": "123"}, "arch": "arm64e",
            "stages": {"xnuloader": {"sha256": sha(self.files["loader.efi"])}}}).encode()
        self.files["boot-payload/SHA256SUMS"] = "".join(
            f"{sha(data)}  {name.removeprefix('boot-payload/')}\n"
            for name, data in self.files.items() if name.startswith("boot-payload/")
            and name not in ("boot-payload/SHA256SUMS", "boot-payload/MANIFEST.json")).encode()
        archive = "haotian-boot-payload-arm64e.tar.gz"
        self.files[archive] = b"test"
        self.files[archive + ".sha256"] = f"{sha(b'test')}  {archive}\n".encode()
        for stem, role in (("loader", "xnuloader"), ("adb-loader/loader-adb", "uefi-loader")):
            digest = sha(self.files[stem + ".efi"])
            name = Path(stem).name + ".efi"
            self.files[stem + ".sha256"] = f"{digest}  {name}\n".encode()
            self.files[stem + ".build.json"] = json.dumps({
                "module": role, "output": {"file": name, "sha256": digest}}).encode()

    def test_arm64e_evidence(self):
        doc = {"schema": "hakios.qemu-boot-test/1", "arch": "arm64e", "label": "uefi-module",
               "passed": True, "timed_out": False, "stages": dict.fromkeys(
                   "openduet_started openduet_mmu_payload openduet_loader_loaded xnuloader_started "
                   "xnuloader_platform xnuloader_jump xnu_darwin_shell".split(), True),
               "assertions": dict.fromkeys("no_panic no_errno_13 loader_pac_roundtrip "
                                           "loader_pac_keymem pac_check_twice".split(), True)}
        check = fetch["check_boot_report"]
        check(doc, "uefi-module", "arm64e")
        with self.assertRaisesRegex(ValueError, "QEMU"):
            check(doc, "stable-opendu", "arm64e")
        for key in ("stages", "assertions"):
            for marker in doc[key]:
                with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "QEMU"):
                    check({**doc, key: {**doc[key], marker: False}}, "uefi-module", "arm64e")

    def test_four_job_layout(self):
        self.split()
        self.check()

    def test_loader_mixup(self):
        self.split()
        self.files["adb-loader/loader-adb.efi"] = self.files["loader.efi"]
        with self.assertRaisesRegex(ValueError, "loader role"):
            self.check()

    def test_missing_nested_log(self):
        self.split()
        del self.files["logs/uefi/adb-loader.log"]
        with self.assertRaisesRegex(ValueError, "archive inventory"):
            self.check()

    def test_digest_mismatch(self):
        with self.assertRaisesRegex(ValueError, "ZIP checksum"):
            self.check(digest="sha256:" + "0" * 64)

    def test_wrong_architecture(self):
        with self.assertRaisesRegex(ValueError, "manifest run"):
            self.check(arch="arm64")

    def test_tampered_loader(self):
        with self.assertRaisesRegex(ValueError, "content mismatch"):
            self.check(replace={"loader.efi": b"invalid"})

    def test_missing_log(self):
        del self.files["logs/hwsched.log"]
        with self.assertRaisesRegex(ValueError, "archive inventory"):
            self.check()

    def test_incomplete_checksums(self):
        self.files["SHA256SUMS"] = b""
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.check()

    def test_path_escape(self):
        with self.assertRaisesRegex(ValueError, "unsafe ZIP"):
            self.check(replace={"../other": b"x"})
        self.assertFalse((self.root / "other").exists())


if __name__ == "__main__":
    unittest.main()
