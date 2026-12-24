"""Exercise actual payload codec and pure GPU parser functions without touching hardware."""
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pack_boot_payload import xnup_pack, xnup_parse, haotian_usb_recipe


class Payload(unittest.TestCase):
    def test_usb(self):
        self.assertEqual(len(haotian_usb_recipe()), 232)

    def test_names(self):
        for name in ("", "cmdline", "a\0b", "a"*16, "α", "loader"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                xnup_pack([("loader", b"x"), (name, b"x")])

    def test_format(self):
        entries = [("a", b"x"), ("b", b"y")]
        good = xnup_pack(entries)
        self.assertEqual(xnup_parse(good), entries)
        for pos, value in [(10, 1), (28, 1), (33, 1), (48, 97), (len(good)-1, 1)]:
            bad = bytearray(good)
            bad[pos] = value
            with self.assertRaises(ValueError):
                xnup_parse(bytes(bad))
        with self.assertRaises(ValueError):
            xnup_parse(good + b"x")
        with self.assertRaises(ValueError):
            xnup_parse(good[:4] + struct.pack("<I", len(good)-32) + good[8:-24])

    @unittest.skipUnless(shutil.which("cc") or shutil.which("clang"), "requires host C compiler")
    def test_adreno(self):
        src = (ROOT / "upstream/kernel/drivers/board/adreno_gen8.c").read_text(encoding="utf8")
        def section(a, b):
            return src[src.index(a):src.index(b, src.index(a))]
        code = "#include <stdbool.h>\n#include <stdint.h>\n#include <string.h>\n#include <stdio.h>\n"
        for name in ("GMU_ITCM_SIZE", "GMU_DTCM_ADDRESS", "GMU_DTCM_SIZE"):
            code += section("#define " + name, "\n") + "\n"
        code += section("enum adreno8_fw_region {", "};") + "};\n"
        code += section("static bool\nadreno8_range_contains", "static bool\nadreno8_cx_is_on")
        code += section("#define ADRENO8_ZAP_SIZE", "static bool\nadreno8_zap_pas")
        code += r"""
int main(int argc, char **argv) {
    unsigned char bytes[1048576];
    FILE *in = argc == 3 ? fopen(argv[2], "rb") : NULL;
    if (!in) return 2;
    size_t n = fread(bytes, 1, sizeof(bytes), in);
    fclose(in);
    struct adreno8_zap_img z;
    return !(argv[1][0] == 'z' ? adreno8_zap_parse(bytes,n,&z) :
                                adreno8_fw_validate(bytes,(uint32_t)n));
}
"""
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / "parser.c"
            tool = Path(d) / ("parser.exe" if os.name == "nt" else "parser")
            source.write_text(code)
            subprocess.run([shutil.which("cc") or shutil.which("clang"), "-std=c11", "-Wall",
                            "-Werror", str(source), "-o", str(tool)], check=True)
            def check(mode, data, valid):
                buf = Path(d) / "fixture"
                buf.write_bytes(data)
                self.assertEqual(subprocess.run([str(tool), mode, str(buf)]).returncode, 0 if valid else 1)
            def rec(a, n=4, t=0, v=0):
                return struct.pack("<4I", a,n,t,v) + bytes(n)
            for data in (b"", rec(0)[:-1], rec(0)+b"x", rec(1), rec(0)+rec(0),
                         rec(0)+rec(16,0), rec(0x60000000), rec(0xfffffffc), rec(0,0)*1025+rec(0)):
                check("gmu", data, False)
            check("gmu", rec(0)+rec(4), True)
            check("gmu", rec(0x60000000,0,1,4096)+rec(0x60000000), True)
            z = bytearray(200)
            z[:7] = b"\x7fELF\1\1\1"
            struct.pack_into("<I4xI", z, 20, 1, 52)
            struct.pack_into("<HHH", z, 40, 52,32,4)
            struct.pack_into("<I", z, 68, 180)
            struct.pack_into("<7I", z, 84, 0,180,0,0,4,4,0x02000000)
            for i in range(2):
                struct.pack_into("<7I", z, 116+32*i, 1,184+4*i,0,4096*i,4,4096,0x08000000)
            check("zap", z, True)
            struct.pack_into("<I", z, 160, 4095)
            check("zap", z, False)
            if "HAOTIAN_FW" in os.environ:
                fw = Path(os.environ["HAOTIAN_FW"])
                check("zap", (fw/"gen80000_zap.mbn").read_bytes(), True)
                check("gmu", (fw/"gen80000_gmu.bin").read_bytes(), True)


if __name__ == "__main__":
    unittest.main()
