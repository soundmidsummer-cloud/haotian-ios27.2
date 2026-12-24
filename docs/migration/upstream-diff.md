# Phase 1 · OOSEX common

https://github.com/oosexgang/hakios-xnu-kernel ，从 f6255b626910bede2f147b91f763af359119fd9f 到 af2c28996adea7dabcc63fe323a8170e1e8b9dd3。共 2749 个可达提交，[提交索引](upstream-history.tsv) 和 [完整目录树](upstream-tree.tsv) 含 1412 个路径。差集 5 个提交含一次合并，0 新增，0 删除，6 修改，+659 / −57。其他远端分支 darwin、gpu-redwood、legacy-hackios、main、mtk、opencore 不作 common 的替身。

|最后变更|文件|增加|移除|
|---|---|---:|---:|
|ca471628dff4fc8f9cf958e7e568020bd61d58b6|components/apple-id/src/inject_mescal.m|42|3|
|e0a081abc507a8856b09576efbfb901dfc7497de|drivers/iokit/BoardGPU.cpp|370|32|
|2d101f8c6bcd4b9871ed94508b1642f27fb90720|graphics/arcturus/runtime/ArcturusEngineCA.m|197|18|
|e6bc7ddbd060034c4f5cd3bca089a9dca091edcf|tools/boards.py|8|4|
|e6bc7ddbd060034c4f5cd3bca089a9dca091edcf|workbench/boards_test.py|24|0|
|e6bc7ddbd060034c4f5cd3bca089a9dca091edcf|workbench/mkboot_test.py|18|0|

## 已有能力和缺口

- build.config.darwin27、darwin/userland/inj26.sh 有 24B119 分支。Documentation/darwin26-boot.md 的 27.2 记录用 iPhone12,1 文件。build.config.common 指向 xnu-12377.121.6。未找到以本机 IPSW 验证 iPhone19,7 的依据。
- 内核走 kernel/overlay、kernel/patches/series、kernel/assemble.sh，35ee9f6d 的 IOKit 与 7822b25e 的 VM 变更已在基线。arch/arm64/boot 内含 Loader。OpenCore 和 OpenDuet 仍为独立源，未发现新 FD 或启动协议增量。
- GPU 和 Metal 有下表所列差异。drivers/board 的 adreno、wifi、bt_uart、ufs、audio、thermal、backlight、sensors、cpufreq 和 fs/apfs 本轮均无增量。没有新增 haotian MHI、WCN7861、AOSS、SM8750 专用设备包或可直接替换的 830 驱动。
- 81aa0e7c 的统一构建、f74d56a7 的 device/common、device/qcom、device/xiaomi/redwood 已在基线。保留 envsetup.sh、Kconfig、Makefile 和 tools/device.py。顶层无 devices、soc、xnuloader、qemu、tests，实际使用 arch/arm64/boot/dts、tools/qemu*、bench 和 workbench。Documentation/ram-budget.md、.github/workflows/check.yml、固件及真机验证说明无增量。
