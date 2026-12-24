# 最终审计与交付状态

审计时间：2026-12-24（UTC）。本轮没有连接、刷写或重启设备；所有真机结论均来自原仓库公开历史记录，或由本仓离线脚本复核脱敏摘要。

## 1. 仓库与历史

|项目|状态|
|---|---|
|新仓库|https://github.com/soundmidsummer-cloud/haotian-ios27.2 ，`main` 以独立根提交 `07f0702a324c5ba763a8be7b6fa73b1097d9d121` 起始，后续逐项提交，无旧仓库父对象（完整列表见 commit-map）|
|远端|`origin` 新仓库；`upstream` OOSEX `oosexgang/hakios-xnu-kernel`；`legacy` 旧仓库 `soundmidsummer-cloud/haotian-hakios`（仅供审计，禁止推送）|
|旧仓库审计|6 个远端分支、0 Tag、431 个远端可达提交；另有本地缓存分支共 21 个引用。完整提交、独有提交、补丁重放与构建证据见 [source-audit](source-audit.md)、[branch-matrix](branch-matrix.md)、[feature-matrix](feature-matrix.md)、[build-history](build-history.md) 及同目录 TSV|
|迁移方式|从 `3a1cf607afc3fe6dedc0754f9638b381fc4186c1` 的源码快照建立干净根提交，逐条记录 `Source:` 和 [commit-map](commit-map.md)；旧仓库不变，不推旧对象/日志/固件/安装包|
|固定上游|OOSEX common `f6255b626910bede2f147b91f763af359119fd9f`；`xnu-opencore@4a434f86`；`xnu-uefi@34f62f9b`；K90 参考 `671bebabf5bdb890cf2b1632554b4c0f33fb8327`（见 `manifests/upstream.lock`、`k90.lock`）|
|目标核验|Apple 恢复包确认 27.2 / 24B119 / iPhone19,7 / V64sAP、Darwin 27.2.0、XNU 13432.42.3~28、内核 arm64e。现有移植仍以 XNU 12377.121.6 + 23G90 用户态基线构建，不把目标版本当作已运行。见 [version-verification](version-verification.md)|

## 2. 功能与代码迁移

- 设备专属：保留 `board.dts`、`soc.dtsi`、`uefi/repo`、两条 OpenDuet 构建路径、`boot/xnuloader`、`boot/uefi-loader`（驻留 ADB）、129 个内核补丁、8 个 OpenCore 补丁、2 个 UEFI 补丁。当前 `board.dts` 已移除面板 cell 标识注释，旧 blob 的历史风险见 [licenses](licenses.md)。
- GPU / Metal：保留 Adreno 830 固件清单与校验、MiniIOSurface/OOM、HWSCHED、SMMU/IOVA、AnnibaleMetal/gpu2 两条图形后端和构建脚本；回移 K90 的 ZAP/GMU 边界校验与 XNUP 名称校验，未宣称 Metal 完整可用。
- 无线/蓝牙：保留 WCN7861（17cb:110e）、AOSS/PDC、MHI/PCIe、PERI 与蓝牙固件区分；明确拒绝把 K90 的 WCN7850（17cb:1107）驱动或固件路径套入。
- 音频/振动/传感/电源：保留 CS35L43、CS40L26A、SPMI/I2C、ADSP、ALS/SSC、SCMI 与热控下限修复；历史真机振动证据与待测项分开标注。
- OOSEX 差异：common 差集 5 个提交（含一次合并），0 新增/删除、6 个修改文件。已回移 `e6bc7ddb` 的外部设备包发现与 workbench 两个测试；`e0a081ab` BoardGPU 与 `kernel-0041` 冲突（`drivers/iokit/BoardGPU.cpp:1868`），保持隔离；`2d101f8c` Arcturus、`ca471628` mescal 暂缓，理由见 [upstream-adoption-plan](upstream-adoption-plan.md) 与 [patch-compatibility](patch-compatibility.md)。
- K90 对照：仅三个仓库固定提交，实际采用三项通用校验（`adreno8_zap.c` 段重叠、`adreno8_wire_private.h` GMU 预留、`xnuloader/mkpayload.py` XNUP 名称/终止项）；`annibalePkg`、供电、功放、BDS、WCN7850、低功耗参数全部排除。新观察到的 `e6958d70` 仅记录在 [k90-sync-report](k90-sync-report.md)，未导入。
- Ultra 对照：[ultra-structure](ultra-structure.md) 记录仅借鉴 AGENTS/TOML/profile/目录分层，未复制其设备配置、DTS、地址或测试数据。

## 3. 长期同步与保护机制

- `upstream.lock` 锁定 URL、分支、提交、适配基线、补丁数量和已知冲突；`manifests/k90.lock` 锁定 K90 三仓库、采用的参考项、排除原因和 Loader 标签。
- 脚本：`sync-upstream.sh`、`upstream-check.sh`、`upstream-diff.sh`、`upstream-sync.sh`（隔离试验，不改设备树与生产锁）、`patch-audit.sh`、`patch-rebase.sh`、`migration-check.sh`、`k90-diff.sh`、`firmware-check.sh`、`verify-build.sh`；同步报告写入 `docs/migration/upstream-sync-report.md`、`k90-sync-report.md`。
- 保护门禁：`manifests/migration.lock` 保护 board/soc/USB/UEFI 构建脚本摘要；`manifests/queue.json` 与 `auxiliary.json` 要求全部补丁分类且带 ABI/来源 SHA；`scripts/public_check.py --history` 检查全部可达对象；`.gitignore` 与 `proprietary-files.txt` 隔离私有输入。

## 4. 构建与测试结果

新仓库 GitHub Actions 实测（不是旧仓库记录）：

|运行|工作流|提交|结果|产物|
|---|---|---|---|---|
|[51592567994](https://github.com/soundmidsummer-cloud/haotian-ios27.2/actions/runs/51592567994)|check|`e1b68865`|success|补丁、设备包、OpenCore/OpenDuet、接口契约、脚本静态检查|
|[51590657357](https://github.com/soundmidsummer-cloud/haotian-ios27.2/actions/runs/51590657357)|check|`8ce6b7f8`|success|同上|
|[51590657253](https://github.com/soundmidsummer-cloud/haotian-ios27.2/actions/runs/51590657253)|24B119 components|`8ce6b7f8`|success|`haotian-userland-24B119-8ce6b7f8…`、`haotian-adb-loader-8ce6b7f8…`|
|[51588055665](https://github.com/soundmidsummer-cloud/haotian-ios27.2/actions/runs/51588055665)|kernel|`fff6849b`|success|`haotian-kernel-fff6849b…`（UEFI、XNULoader、XNU、ath12k、Darwin 26、QEMU 双链、payload）|
|51592568361|kernel|`e1b68865`|success|重跑 XNU、UEFI、XNULoader、boot-payload 与单独 Metal（Intel macOS `macos-15-intel`）；两条 QEMU 链通过，Metal 交叉编译成功|
|51589676737|kernel|`9c607443`|旧轮次：UEFI/Loader 成功，Metal 被取消，已由新提交取代|旧轮次不用于证明新提交；取消原因是 arm64 Runner 容量，不是编译错误|

产物 ZIP 摘要（已下载到本机 `deliverables/`，非仓库内容）：

|产物|字节|SHA256|
|---|---|---|
|`haotian-kernel-fff6849be43945d0e6394d5cb5a35efcb85cf52d.zip`|44,390,856|`759936a0276adc55c4dc8406ac41cf34c07fcdcdfd0868ff1854091049466aad`|
|`haotian-adb-loader-8ce6b7f82319b595607ec02f35cbc7ea02c96d23.zip`|128,491|`0489973baa4173daff59b7e8d9a93be2d8c7049a81327d79cec5157dac75e60c`|
|`haotian-userland-24B119-8ce6b7f82319b595607ec02f35cbc7ea02c96d23.zip`|26,651|`f38f265e9fb78b754dccbb63b459fcbd45cabab18e4ad7d07ded92a81a899499`|
|`haotian-annibale-metal-arm64e-fff6849be43945d0e6394d5cb5a35efcb85cf52d.zip`|2,862,756|`91f60647ded468fd331d8ef6b23a3c366c84916d234e2d382332fbd5227276eb`|
|`haotian-kernel-e1b6886575946572ac3eefcf08534297b15d0867.zip`|44,390,218|`c2d75b0a5c4be4b014e39a258914d223e12ebe72551db6ce60513ef9814d03db`|
|`haotian-annibale-metal-arm64e-e1b6886575946572ac3eefcf08534297b15d0867.zip`|2,862,756|`003b152192dd471678c7c6f13314533c6a11309b92c45360e9c0be1f7a087fdf`|
|`haotian-uefi-e1b6886575946572ac3eefcf08534297b15d0867.zip`|113,550|`ccf322ca6c07f76581efaeb61a23e17cd8b94f61ddc6d7ff0f2e53143d02abcc`|
|`haotian-xnuloader-e1b6886575946572ac3eefcf08534297b15d0867.zip`|121,691|`4d51821382d974c3df5bf4e10e1837962c75e6261a300a06b2f7a4623f4fef4d`|
|`haotian-xnu-e1b6886575946572ac3eefcf08534297b15d0867.zip`|9,051,936|`293ac4febc6b414e1ae460f9aae8659becf8e5e195cbe97f5095fd5639d8c536`|

Metal 产物已解包核对：`libannibaleair.dylib`（13,840,080 B）与 `AnnibaleMetal.bundle/AnnibaleMetal`（486,864 B）均为 `MH_MAGIC_64`、CPU `arm64e`（subtype `0x80000002`），内部 `SHA256SUMS.txt` 全部一致。构建成功仅说明主机交叉编译通过，不代表系统 Metal 或帧呈现已经真机验证。

本地复核（Linux/WSL）：

- `python3 scripts/maintenance.py migration-check`：补丁队列、保护摘要、锁一致性与公开扫描通过。
- `python3 scripts/public_check.py --history`：通过；只对两个已知历史 blob（原 `board.dts` 与首次撰写说明的 `licenses.md` 旧版本）打印提示，当前树与其他对象全部通过。
- `bash scripts/verify-build.sh`：退出 0；含 XNU 补丁应用、host 单元测试、SM8750 驱动模拟、OpenDuet 离线证据测试、板包与 workbench 检查。日志留存本机 `out-linux/`。
- 两条 QEMU 启动链（稳定 OpenDuet 与 `uefi` 模块）此前已在本地回放进 Darwin shell，复跑命令见 [构建与下载](../build/README.md)。本轮机测结果以最新 CI 运行的 `qemu-boot-*.json` 为准。

### 本轮 kernel 运行结论

- [run 51592568361](https://github.com/soundmidsummer-cloud/haotian-ios27.2/actions/runs/51592568361) 于 2026-12-24T13:31Z 完成，结论 `success`；uefi、xnu、xnuloader、device-metal（`macos-15-intel`）和 boot-payload 五个作业全部成功。旧 `macos-15` 队列容量问题不再复现。
- `deliverables/kernel/qemu-boot-stable.json` 与 `qemu-boot-uefi.json` 均为 `passed: true`、`timed_out: false`、`arch: arm64e`，全部启动阶段为 true，`no_panic`、`no_errno_13`、`loader_pac_roundtrip`、`loader_pac_keymem`、`pac_check_twice` 断言通过。
- `build-manifest.json` 记录 `head = e1b6886575946572ac3eefcf08534297b15d0867`、`worktree_clean = true`；XNULoader 记录 `board.name = haotian`、`payload_base = 0xB9000000`、`payload_max = 0x04000000`（`loader.efi` 93,184 B，SHA256 `09b0c4705bdbb641e20f75472d31e0b0e46f33e69858e444a9c0f4091ebed32f`）。
- Metal 作业在 Intel runner 交叉编译成功；新旧两轮产物 ZIP 字节相同（2,862,756 B），但外层摘要因压缩字节不同而不同，均已在本地 `deliverables/SHA256SUMS` 固定。该成功仍只是构建与 QEMU 证据，不是真机 Metal 验证。

## 5. 许可、隐私与安全

- 许可证为多许可分发，未统一改写；APSL-2.0、MIT、OFL-1.1、K90 通知及各第三方通知均在 `LICENSES/`、`NOTICE.md`、`uefi/repo/NOTICE.md` 保留。详见 [licenses](licenses.md)。
- 未提交 Apple IPSW/KernelCache、厂商固件、序列号、IMEI/MAC、日志或凭据；专有输入仅以 `proprietary-files.txt` 记录文件名与本地摘要。
- 历史风险：首个提交中的旧 `board.dts` blob `3997b5b2…` 仍含面板标识注释；`9764a45` 已从 HEAD 移除并加检查。首次说明文档的提交 `299a42f` 曾复述该值，已在 `1d3d6a2` 删除；按禁止强推未改写这两个历史对象，已在 [licenses](licenses.md) 记录并列入检查器已知历史例外。该值是否逐屏唯一未确认，是否另行清理历史由持有人决定。

## 6. 未完成与待验证（不标为已完成）

- 真机：本轮未做任何设备操作。产品启动、USB3/Type-C、长稳、图形帧呈现、Wi-Fi 2.4/5G 与重连、蓝牙并发、音频路由、充电/热控稳态、蜂窝/GNSS 等 10 项任务与回退步骤见 [真机验证表](../testing/device.md)。
- 27.2 全系统：目前仅独立构建 arm64e 音频/亮度/背光模块与包元数据核验；完整 24B119 用户态、dyld/共享缓存/IOKit 兼容未验证。
- 内核：OOSEX 新版 `BoardGPU` 与 `kernel-0041` 冲突未解；12377 内核未迁移到目标 13432。
- 硬件：WCN7861 无线时序、UIM、稳态功耗与 GPU 热复位仍待独立轮次；Metal 编译成功不等于系统 Metal 完整可用。
- 依赖上游的 `uefi/repo` 文档内少量相对链接指向快照未包含的 `Documentation/` 文件，属上游快照内容，本轮未改其源码。

## 7. 后续路线

1. 用 24B119 用户态逐层核对 dyld、共享缓存、IOKit selector 与 launchd 服务，只在同版接口确认后推进启动。
2. 以隔离分支尝试解决 `BoardGPU` 上游更新与 `kernel-0041` 的冲突，先跑尺寸溢出/回收/OOM 主机测试。
3. 按真机表完成单变量轮次：旧版 USB2/ADB 复核 → 图形与内存 → 无线/蓝牙 → 音频振动 → 电源热控 → 蜂窝/GNSS；所有原始日志留本地。
4. 用 `scripts/upstream-check.sh` / `k90-diff.sh` 定期消费上游与参考报告，逐批采纳并记录来源与回滚。
