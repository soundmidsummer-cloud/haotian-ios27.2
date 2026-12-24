# 许可、隐私与发布边界

本仓是多许可证源码分发，不对第三方代码作统一重新许可。根 `LICENSE` 与 `NOTICE.md` 保留原工程声明；`LICENSES/` 保存 APSL-2.0、MIT、OFL-1.1 和 K90 参考项目的 APSL-2.0 与第三方通知。文件级版权与 SPDX 标识优先于本说明。

## 组件与许可

|组件或来源|位置|许可与保留方式|
|---|---|---|
|本项目脚本、文档与设备描述|`scripts/`、`docs/`、`board.dts`、`soc.dtsi`、`kits/`、`boot/`|MIT，见 `LICENSES/MIT`。`board.dts` / `soc.dtsi` 的格式与设备包工具源自 HakiOS，按 APSL-2.0 保留。|
|保留的 UEFI 源码快照|xnu-uefi `v0.8.0` `34f62f9b`，`uefi/repo/`|APSL-2.0（loader/内核衍生）、MIT（tools/docs）、OFL-1.1（字体）。完整通知见 `uefi/repo/NOTICE.md`，目录内 `LICENSES/` 保留原文，未改许可。|
|OpenDuet 稳定路径|`oosexgang/xnu-opencore@4a434f86` + `patches/opencore-*.patch`|沿用上游仓库 NOTICE 与许可；补丁不改变原文件许可。|
|XNU 12377 与通用驱动|`upstream.lock` 的 OOSEX `f6255b62` + `patches/kernel-*.patch`|APSL-2.0 为主；内核构建另链接 ath12k（BSD-3-Clause-Clear）、UniXNU Ath12kWifi（BSD-2-Clause-Patent）、FreeBSD LinuxKPI（BSD-2-Clause），通知保留在 OOSEX `K90-NOTICES.md` / 上游树。|
|XNULoader|`boot/xnuloader/`、内核树 `arch/arm64/boot/`|APSL-2.0；本仓只保留构建适配与板包，不复制上游源码进仓。|
|K90 参考回移|`adreno8_zap.c`、`adreno8_wire_private.h`、`xnuloader/mkpayload.py` 对应补丁|原仓库 `iola1999/hackios-xnu-kernel@671bebab`，APSL-2.0；参考通知见 `LICENSES/K90-APSL-2.0`、`LICENSES/K90-NOTICES.md`。只回移列出的校验逻辑，未整体导入 `annibalePkg` 或 WCN7850 代码。|
|Mesa / Freedreno / AnnibaleMetal|`scripts/build-annibale-metal.sh`、`patches/annibale/`、`patches/gpu2/`|沿用 Mesa（MIT）与 K90 上游通知；仅补丁与构建脚本入仓，不含预编译库。|
|设备树与固件清单|`board.dts`、`soc.dtsi`、`device/`、`proprietary-files.txt`|本仓只保存 haotian 地址与参数描述，不保存厂商 dtb、固件或校准文件。清单仅是文件名与本地校验摘要。|

`LICENSES/K90-NOTICES.md` 同时保存了 UniXNU Ath12kWifi 的 BSD-2-Clause-Patent、ath12k 的 BSD-3-Clause-Clear（含 Qualcomm 版权行）以及 FreeBSD LinuxKPI 的 BSD-2-Clause 文本。任何再分发应保留这些通知与 `uefi/repo/NOTICE.md`。未验证授权的文件不得合入。

## 禁止进入公开仓库或 CI 的内容

Apple IPSW、KernelCache、DeviceTree、系统镜像与解包文件；Qualcomm/小米固件（ADSP、GPU、Wi-Fi、蓝牙、触摸、调制解调器等）；设备序列号、IMEI/IMSI/ICCID、MAC、Wi-Fi 密码、面板或摄像头校准数据；原始 ADB/UEFI/内核日志；Token、SSH 私钥与证书。`proprietary-files.txt` 中带摘要的项只用于本地校验，用户须从自己有权使用的设备或系统包提取到 `private/` 或仓库外。

`.gitignore` 排除了 `private/`、`work/`、`out-*/`、`*.ipsw`、`*.im4*`、`*.mbn`、`*.fw`、`*.bin`、`*.tlv`、`*.log`、`*.efi` 等路径。`scripts/public_check.py` 检查被跟踪文件与可达 Git 对象；CI 的 `check` 工作流执行无 `--history` 版本，维护者本地执行 `--history` 会先扫描工作树再扫描全部对象。本轮 `--history` 通过 823 个对象，并只对下述已知历史 blob 输出提示，不打印匹配内容。

## 历史显示屏标识风险

原始 `board.dts` 第 22 行注释含有一段以 `cell id` 开头的显示屏面板字符串（不在本文复述），该内容出现在新仓库首个提交 `07f0702` 引用的旧 blob `3997b5b2bc42d1b7834ebc434c748636bcc3d6de` 中，也存在于旧仓库 `haotian-hakios` 的公开历史。该值看似显示屏面板批次/型号标识；无法仅凭仓库证据确认它是否逐屏唯一。已执行：

1. 提交 `9764a45` 从当前 `board.dts` 移除该注释并更新 `manifests/migration.lock` 的保护摘要。
2. `scripts/public_check.py` 新增面板标识规则，阻止新文件包含同类内容。
3. 按不强制推送、不改写旧历史的约束，没有重写 `07f0702` 或旧仓库历史。因此该字符串仍可从公开 Git 历史读取。若持有人确认它属于需清除的标识，应由持有人在协调后决定是否重写历史并轮换相关凭据/记录；本仓库不擅自强制推送。
4. 本轮撰写本说明时，曾于提交 `299a42f` 的 `docs/migration/licenses.md` 中复述该字符串，随后在 `1d3d6a2` 从当前文件删除。按不强制推送约束未改写 `299a42f`，所以历史对象 `2c5732bf…` 仍含该值。`scripts/public_check.py --history` 只把旧 `board.dts` blob 与这一个文档 blob 作为已知历史例外并打印提示，其余对象仍阻止；当前树已不含该值。

## 其他审计结论

- 旧仓库分支、提交、CI 产物元数据仅作审计记录，未整体推送；新仓为独立根提交并逐条记录来源 SHA（见 `commit-map.md`）。
- 第三方代码未合并成单一许可证；新增 K90 回移补丁附来源 SHA、ABI 与测试。
- 本仓不含构建出的固件、IPSW 或可刷写整包；Actions 产物仅用于构建与验证，README 明确提示不要直接刷写。
