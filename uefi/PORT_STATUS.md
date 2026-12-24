# UEFI / USB 状态 — haotian

本轮未连接或操作手机。以下状态区分历史真机记录、离线复核与主机模拟；真机结论来自原仓库公开的冷启动/恢复启动记录，原始日志仅保留在本地。状态标签：`NOT_IMPLEMENTED` / `IMPLEMENTED` / `BUILD_VERIFIED` / `DEVICE_VERIFIED`。

|功能|状态|依据与边界|
|---|---|---|
|USB 2 High-Speed Device Mode + ADB|`DEVICE_VERIFIED`（历史）|原 `fastboot boot` 与 `boot_a` 双启动恢复路径可枚举 `UEFI000001`、`18d1:d001` 并执行 `adb shell info/log`。仅为 USB2 小流量；不代表 USB3、Type-C/PD 或大流量稳定。|
|RPMh USB LDO 5 路供电|`DEVICE_VERIFIED`（历史记录），离线复核通过|历史冷启动记录按顺序出现 `ldob15`、`ldob5`、`ldod2`、`ldog3`、`ldof1` 五路资源投票日志。当时 ABL 已预先上电，不能单独证明这些投票为枚举所必需。|
|SPMI PMIC arbiter v7 与 repeater 状态读取|`DEVICE_VERIFIED`（历史读路径）|历史记录为 `already enabled and OK 0x8080`，repeater 读路径与“已启用则零写”分支成立；repeater 未启用时的写/初始化分支仅主机模拟覆盖。|
|M31 eUSB2 PHY 初始化与 DWC3 枚举|`DEVICE_VERIFIED`（历史）|历史记录包含 PHY 寄存器读回、QSCRATCH 配置、DWC3 bus 与 ADB 主机连接；本轮用离线脚本复核同一份脱敏摘要，按顺序识别上述里程碑。|
|UEFI 双路径|`BUILD_VERIFIED` + 历史真机|保留 OpenDuet 稳定路径与含 `uefi/patches/0001..0002` 的 `uefi/repo` 路径；两条路径均在本地 QEMU 回放进入 shell。|
|驻留 ADB Loader|`BUILD_VERIFIED`|独立构建 `boot/uefi-loader`，产物 `loader.efi` 与哈希经 CI 输出；不替代已验证的普通 XNULoader 路径。|
|USB3 / QMP combo PHY / Type-C PD|`NOT_IMPLEMENTED` / 未验证|不得把 USB2 结果报告为 USB3 可用。|
|SMMU 改写、失败回退、shutdown|`BUILD_VERIFIED`（历史主机模拟）|真机未触发相应分支。|

构建与复核入口：`bash uefi/build.sh --tests`、`bash boot/uefi-loader/build.sh`、`bash scripts/test-duet-usb.sh`、`bash scripts/test-duet-usb-hw.sh`。详细功能矩阵与真机待测项见 [feature-matrix](../docs/migration/feature-matrix.md)、[硬件说明](../docs/hardware/README.md) 与 [真机验证表](../docs/testing/device.md)。
