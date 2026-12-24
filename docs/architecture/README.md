# 依赖、补丁和回滚

|层|权威输入|构建位置及职责|
|---|---|---|
|XNU 和通用驱动|根 `upstream.lock` 的 kernel / xnuloader|`upstream/kernel` 内的 kernel、arch/arm64、drivers、soc、darwin、workbench。由脚本按提交获取，构建改动保存在 patches|
|SM8750 与设备|`soc.dtsi`、`board.dts`、`device/xiaomi/haotian/usb.plist`|`tools/device.py` 按 haotian 导入。现有接口需要同一板包目录下的 DTS、DTSI、README|
|固件入口|`uefi/module.json`、`uefi/repo`、`uefi/patches`|FD 从原快照或 34f62f9b 加两补丁构建。稳定 OpenDuet.bin 由独立 xnu-opencore 加八补丁提供|
|装载器|`boot/xnuloader`、`boot/uefi-loader`|常规载荷与驻留 ADB 分开。后者在临时副本应用二级核启动兼容补丁，原快照保持原状|
|Darwin 与图形|`profiles/os`、`userland`、`tools`、`patches/annibale`、`patches/gpu2`|Darwin 26、24B119 子集及两个图形后端各自锁版本。后端不叠装|
|构建与交付|`scripts`、`tests`、`.github/workflows`|源码包由 git archive 生成。CI 保留构建清单和摘要。`work/`、`private/` 与本地输出不提交|

## 从发现更新到审核

1. `bash scripts/upstream-check.sh` 比较已用、已见及远端 SHA。`bash scripts/upstream-diff.sh` 写入[文件差异](../migration/upstream-sync-report.md)。`bash scripts/k90-diff.sh` 单独生成[参考报告](../migration/k90-sync-report.md)。定时检查仅上传报告。
2. `bash scripts/upstream-sync.sh` 在独立 bare 仓库取完整差集并重放，跳过已经进入上游的回移。非快进或冲突返回非零。`patch-rebase.sh` 与其共享实现。遇冲突保留日志及原 pin，不对设备文件做覆盖式处理。
3. 审查新源后可用 `bash scripts/patch-rebase.sh --commit <完整SHA> --stage ../review-kernel`。只有顺序重放通过才在新的仓库外目录生成 detached checkout，逐项应用到索引，树 ID 必须与隔离重放一致。指定路径不能已存在。可执行 `git -C ../review-kernel diff --cached --stat`。不要运行未经审查的外部代码。
4. 在新分支提升已审候选，核对 `git grep -n <旧SHA>`。更新根锁中 kernel 和 xnuloader、模块及工作流中的对应 pin、`manifests/upstream.lock` 的时间和冲突表。删除确认已包含的回移，更新队列、计数、来源、构建清单与 ABI 注释。历史报告保留原 SHA。`manifests/migration.lock` 的设备保护项变化需要独立证据。
5. 新检出运行[构建检查](../build/README.md)。确认 `patch-audit` 的树、host、macOS、QEMU 和固件清单。在一个评审批次内提交锁及队列，保留 CI 链接。失败时不提升。已提交的更新通过 `git revert <同步提交>` 生成反向提交，在干净检出按锁重建。多提交批次按最新到最旧顺序撤销。可用 `git worktree add --detach ../known-good <已验证提交>` 对照。无需强推或清理使用者的工作目录。

本轮核对的三个重放树依次为 kernel `fa5025613578a7ac3caf256269e11f59b3a04f07`、OpenCore `e26548f90408fdb81a4fe1bec336775cf70920cd`、UEFI `2633a794c40d0b6bb70731d98c5191c6a75baab2`。从 f6255b62 另建的内核候选目录给出相同的树。切换到 af2c2899 时在 0041 停止。
