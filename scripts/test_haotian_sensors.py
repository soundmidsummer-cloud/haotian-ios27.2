import tempfile
import unittest
from pathlib import Path
from haotian_sensors import stage, ROOTS


class Sensors(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name)/'src'
        self.out = Path(tmp.name)/'out'
        for tree in ROOTS:
            (self.src/tree).mkdir(parents=True)
        (self.src/'device').write_text('haotian')
        (self.src/ROOTS[0]/'config').mkdir()
        (self.src/ROOTS[0]/'config/light.json').write_text('{}')
        self.reg = self.src/ROOTS[1]/'entry'
        self.reg.write_bytes(b'abc')

    def test_manifest(self):
        stage(self.src, self.out)
        self.assertEqual((self.out/'manifest').read_bytes(),
                         b'mnt/vendor/persist/sensors/registry/entry\nvendor/etc/sensors/config/light.json\n')
        self.assertEqual((self.out/ROOTS[1]/'entry').read_bytes(), b'abc')

    def test_wrong_device(self):
        (self.src/'device').write_text('pkr110')
        self.assertRaises(ValueError, stage, self.src, self.out)

    def test_incomplete(self):
        self.reg.unlink()
        self.assertRaises(ValueError, stage, self.src, self.out)

    def test_link(self):
        self.reg.unlink()
        try:
            self.reg.symlink_to(self.src/'device')
        except OSError as exc:
            if getattr(exc, 'winerror', None) == 1314:
                self.skipTest('Windows symlink privilege unavailable; covered by Linux CI')
            raise
        self.assertRaises(ValueError, stage, self.src, self.out)


if __name__ == '__main__':
    unittest.main()
