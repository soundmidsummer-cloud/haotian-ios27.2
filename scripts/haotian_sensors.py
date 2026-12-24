"""Stage only local haotian SSC inputs. No device writes or network access."""
from pathlib import Path
import argparse
import re
import subprocess

ROOTS = ('vendor/etc/sensors', 'mnt/vendor/persist/sensors/registry')
SOC = ('soc_id', 'revision', 'platform_subtype_id', 'platform_version', 'hw_platform', 'platform_subtype')


def collect(dest, adb):
    def read(*args):
        return subprocess.check_output([adb, *args], timeout=60)
    if read('shell', 'getprop', 'ro.product.device').strip() != b'haotian':
        raise ValueError('requires one authorized haotian Android device')
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name in ROOTS:
        target = dest/name
        target.parent.mkdir(parents=True, exist_ok=True)
        read('pull', '/'+name, str(target))
    soc = dest/'sys/devices/soc0'
    soc.mkdir(parents=True)
    for name in SOC:
        try:
            data = read('exec-out', 'cat', '/sys/devices/soc0/'+name)
        except subprocess.CalledProcessError:
            continue
        if re.fullmatch(rb'[a-zA-Z0-9._ -]{1,80}\r?\n?', data):
            (soc/name).write_bytes(data)
    (dest/'device').write_text('haotian\n', encoding='ascii')


def stage(src, dest):
    if src.is_symlink() or (src/'device').is_symlink() or (src/'device').read_bytes().strip() != b'haotian':
        raise ValueError('missing haotian source marker')
    files = []
    total = 0
    for path in src.rglob('*'):
        name = path.relative_to(src).as_posix()
        if path.is_symlink() or '..' in name or not re.fullmatch(r'[a-zA-Z0-9_.+/-]+', name):
            raise ValueError('unsafe sensor path')
        if path.is_dir() or name == 'device':
            continue
        if not (name.startswith(tuple(r+'/' for r in ROOTS)) or name in ['sys/devices/soc0/'+n for n in SOC]):
            raise ValueError('unexpected file outside sensor tree')
        if not path.is_file() or len(name) > 180:
            raise ValueError('invalid FastRPC input')
        total += path.stat().st_size
        if total > 16*1024*1024:
            raise ValueError('sensor inputs exceed 16 MiB')
        if path.stat().st_size:
            files.append(name)
    for prefix in ('vendor/etc/sensors/config/', ROOTS[1]+'/'):
        if not any(n.startswith(prefix) for n in files):
            raise ValueError('missing or unreadable Android directory '+prefix)
    dest.mkdir(parents=True, exist_ok=False)
    for name in files:
        (dest/name).parent.mkdir(parents=True, exist_ok=True)
        (dest/name).write_bytes((src/name).read_bytes())
    (dest/'manifest').write_bytes(('\n'.join(sorted(files))+'\n').encode('ascii'))
    print('Staged', len(files), 'private haotian sensor files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('--adb', default='adb')
    parser.add_argument('--stage', type=Path)
    args = parser.parse_args()
    if args.stage:
        stage(args.source, args.stage)
    else:
        collect(args.source, args.adb)
