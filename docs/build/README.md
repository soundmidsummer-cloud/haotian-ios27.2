# 构建与下载

## Windows 与 Linux

Windows + Antigravity 可以直接打开根目录。Git 克隆时指定 `-c core.autocrlf=false`。用 WSL 2 的 Ubuntu 24.04 运行 Bash、编译器和 QEMU。含空格的路径需加双引号。Python 3.11 以上可在 PowerShell 中运行 `python scripts/maintenance.py migration-check`。Windows 无创建符号链接权限时，相关反例还要在 Linux 执行。

Linux 需要 Git、Python 3.11+、Bash、GNU coreutils、patch、Clang、LLD、LLVM、make、shellcheck 和 qemu-system-arm。以下命令在根目录的干净检出中运行，不连接手机。已有上游改动时保留原目录，另建工作树。

```sh
bash scripts/sync-upstream.sh
bash scripts/patch-audit.sh
bash scripts/apply-patches.sh
bash scripts/verify-build.sh
bash scripts/verify-build-gates.sh --static
python3 scripts/test-hwsched.py
python3 upstream/kernel/workbench/boards_test.py
python3 upstream/kernel/workbench/mkboot_test.py
bash tests/drivers.sh
bash scripts/test-duet-usb.sh
bash scripts/test-duet-usb-hw.sh
mkdir -p out-linux
bash uefi/build.sh --tests --out "$PWD/out-linux"
bash boot/xnuloader/build.sh --kernel "$PWD/upstream/kernel" --out "$PWD/out-linux"
bash boot/uefi-loader/build.sh --out "$PWD/out-linux/adb-loader"
python3 scripts/test-boot-interface.py --repo . --uefi-upstream upstream/uefi
```

上游通用组件、OpenCore 与 UEFI 的固定提交在 [upstream.lock](../../upstream.lock)。`sync-upstream.sh` 按锁取源，`upstream-sync.sh` 试验新版本，两者方向不同。[维护办法](../architecture/README.md)

## macOS 与 GitHub Actions

|工作流|内容|输出|
|---|---|---|
|[check](../../.github/workflows/check.yml)|Linux 补丁、源码边界、固件清单、静态检查、host、OpenCore 与接口。手动或定时也查来源变化|源比较报告|
|[kernel](../../.github/workflows/kernel-macos.yml)|macOS 15 Intel、Xcode、iPhoneOS SDK、LLVM 19.1.7、Python 3.12。构建 XNU、ath12k、OpenDuet、XNULoader、Darwin 26 与图形组件。Ubuntu 消费组件，装配、QEMU、校验|`haotian-kernel-<SHA>` 和独立组件。Metal 单独出包|
|[24B119 components](../../.github/workflows/target.yml)|在已打补丁的上游源旁运行 `bash userland/build-24B119.sh`。Linux 作业测试 GPU、模拟驱动并从预留源码构建 ADB EFI|`haotian-userland-24B119-<SHA>`、`haotian-adb-loader-<SHA>`|
|[Release source](../../.github/workflows/source-package.yml)|手动或 v 前缀 tag，检查源码边界后使用 git archive|`haotian-source.tar.gz` 与 SHA256SUMS。仅源码，不产生可刷写版本|

macOS 上可选择 Actions 的 Run workflow，默认 arm64e。arm64 为对照。备用 GPU2 与蜂窝模块可分别手动构建。合并内核包不内嵌 ADB EFI。需要设备树的公开构建用占位身份，独立 Loader 不等于可运行的目标系统。

## 复核产物

从对应运行取得完整 40 位 SHA、run ID 和 GitHub ZIP 摘要。已登录 gh 时可直接取包。将命令中的变量设置为当前构建的值。离线模式使用独立取得的可信摘要，勿以下载文件本身作为唯一依据。

```sh
python3 scripts/fetch-artifact.py --run "$RUN_ID" --sha "$SHA" --verify-only
python3 scripts/fetch-artifact.py --run "$RUN_ID" --sha "$SHA" --zip "$ZIP" --digest "$DIGEST" --verify-only
python3 scripts/pack_boot_payload.py --verify "$ARTIFACTS/boot-payload"
bash scripts/qemu-replay.sh "$ARTIFACTS" out-linux/new-round
```

`ARTIFACTS` 指向已验 ZIP 的展开目录。离线校验包含外层散列、内部文件集、构建 SHA、架构、角色、两条启动链的断言和 XNUP。重新跑 QEMU 需要内存可容纳 6 GiB 客体，两个实例串行。日志留在本地输出目录。macOS 或 Linux 可在原构建检出上用 `bash scripts/verify-build.sh --directory "$ARTIFACTS"` 做附加检查。

`proprietary-files.txt` 的 `-` 表示该项未锁定摘要。`bash scripts/firmware-check.sh` 单独运行只检查清单，`bash scripts/firmware-check.sh --directory private/gpu --group gpu` 才读取文件。Apple 输入与其他本地材料见[版本核验](../migration/version-verification.md)及[硬件资料](../hardware/README.md)。
