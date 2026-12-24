# Xiaomi 15 Pro · haotian

[中文](README.md) · [Build](docs/build/README.md) · [Evidence](docs/migration/final-audit.md) · [Sources](docs/migration/commit-map.md)

This standalone SM8750 device package targets **iOS 27.2 (24B119), arm64e**. Apple’s iPhone19,7 restore metadata and kernel identify Darwin 27.2.0 and XNU 13432.42.3~28. The port still builds XNU 12377.121.6 with a 23G90 baseline. Two QEMU paths reach the Darwin shell. Three 24B119 audio and display modules have separate builds. Compatibility with the full target userland and boot on the phone remain open.

Use a clean Git checkout with LF endings, Python 3.11+, Bash and LLVM on Linux or WSL 2. Use macOS and Xcode for XNU and iPhoneOS modules.

```sh
bash scripts/sync-upstream.sh
bash scripts/patch-audit.sh
bash scripts/apply-patches.sh
bash scripts/verify-build.sh
python3 scripts/verify_os.py
```

OOSEX common is the only kernel upstream. K90 provides selected reference implementations. Ultra informed the directory layout. The board, SoC description and original UEFI come from haotian. [Review the pins](feeds.toml) before any update. `bash scripts/upstream-sync.sh` tests replay in isolation and reports conflicts without changing the device checkout.

Keep Apple files, hardware firmware, identifiers and unredacted evidence outside Git. CI artifacts use placeholder identity where private inputs are unavailable. Do not flash them. See [notices](docs/migration/licenses.md) for component licensing.
