# Xiaomi 15 Pro · haotian

[English](README_EN.md) · [构建](docs/build/README.md) · [验证记录](docs/migration/final-audit.md) · [硬件与真机任务](docs/testing/device.md) · [提交来源](docs/migration/commit-map.md)

这是 Xiaomi 15 Pro 的独立 SM8750 设备包。目标为 **iOS 27.2 / 24B119 / arm64e**。现有内核和目标系统版本不同，完整系统启动仍待验证。请勿直接刷写 Actions 产物。

|问题|可复查的结果|
|---|---|
|24B119 对应什么版本？|Apple 文件确认 iPhone19,7 / V64sAP、Darwin 27.2.0、XNU 13432.42.3~28。[核验方法](docs/migration/version-verification.md)|
|现在能构建什么？|XNU 12377.121.6、OpenCore/OpenDuet、保留的 UEFI、两种 Loader、Darwin 26 基线和图形组件。QEMU 在两条链路进入 shell。|
|27.2 有哪些实际产物？|独立 arm64e 音频、亮度和背光模块。没有完整系统镜像。旧 23G90 打包脚本拒绝更改版本标签。|
|有哪些真机证据？|旧版 USB2、ADB、物理振动等记录见[功能矩阵](docs/migration/feature-matrix.md)。本轮没有接触手机。|

## 从干净检出开始

在 Linux 或 Windows 的 WSL 2 中使用 Git、Bash、Python 3.11+、Clang、LLD、LLVM 和 patch。macOS 的 XNU 与用户态构建见[工作流](.github/workflows)。构建不读取旧仓库。

```sh
git clone -c core.autocrlf=false https://github.com/soundmidsummer-cloud/haotian-ios27.2.git
cd haotian-ios27.2
python3 scripts/maintenance.py migration-check
bash scripts/sync-upstream.sh
bash scripts/patch-audit.sh
bash scripts/apply-patches.sh
bash scripts/verify-build.sh
python3 scripts/verify_os.py
```

## 代码与证据

- [设备索引](board.toml) 指向 `board.dts`、`soc.dtsi`、USB 参数和两个启动模块。沿用 OOSEX 的板包接口。[架构与同步](docs/architecture/README.md) 解释构建目录及回滚操作。
- [移植计划](docs/migration/migration-plan.md) 串联[原仓库](docs/migration/source-audit.md)、[六个分支](docs/migration/branch-matrix.md)、[构建历史](docs/migration/build-history.md)、[上游差异](docs/migration/upstream-diff.md)、[K90](docs/migration/k90-reference-diff.md) 和 [15 Ultra](docs/migration/ultra-structure.md)。
- [上游采纳表](docs/migration/upstream-adoption-plan.md) 和 [K90 采纳表](docs/migration/k90-adoption-plan.md) 解释已回移内容和暂缓项。[补丁清单](manifests/queue.json) 记录生产队列，[辅助清单](manifests/auxiliary.json) 记录单独构建及隔离项。
- [本地输入](proprietary-files.txt) 请自行从有权使用的设备和系统包提取。只在 `private/` 或仓库外保存。请勿上传设备日志、标识、校准数据、固件或系统文件。[许可与发布边界](docs/migration/licenses.md)

## 下一步

先完成 24B119 用户态与 12377 接口的逐项验证，尤其是 dyld、IOKit、共享缓存和启动服务。再独立处理 BoardGPU 内存预算冲突、WCN7861 无线时序、UIM 和稳态功耗。每轮只切换一项，记录同一批次的构建摘要和脱敏现象。
