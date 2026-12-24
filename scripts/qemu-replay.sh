#!/usr/bin/env bash
# Local arm64e replay of kernel-macos.yml from a verified, unpacked artifact.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ "$#" -ne 2 ]; then
    echo 'usage: bash scripts/qemu-replay.sh ARTIFACTS NEW_OUTPUT_DIRECTORY' >&2
    exit 2
fi
OUT=$(cd "$1" && pwd)
command -v qemu-system-aarch64 >/dev/null
python3 scripts/pack_boot_payload.py --verify "$OUT/boot-payload"
(cd "$OUT" && sha256sum -c SHA256SUMS && sha256sum -c uefi.sha256)
mkdir -- "$2"
QDIR=$(cd "$2" && pwd)
common=(--artifacts "$OUT" --kernel "$PWD/upstream/kernel" --arch arm64e --out "$QDIR")
python3 scripts/make_qemu_chain_image.py --kind stable --libs "$PWD/upstream/bootloader" "${common[@]}"
python3 scripts/make_qemu_chain_image.py --kind uefi --libs "$PWD/uefi/repo/boot/opencore" \
    "${common[@]}" --root-img "$QDIR/qemu_root.img"
for kind in stable uefi; do
    label=stable-opendu
    if [ "$kind" = uefi ]; then label=uefi-module; fi
    python3 scripts/qemu_boot_test.py --image "$QDIR/qemu-duet-$kind.img" --arch arm64e --label "$label" \
        --log "$QDIR/qemu-boot-$kind.log" --json "$QDIR/qemu-boot-$kind.json"
done
