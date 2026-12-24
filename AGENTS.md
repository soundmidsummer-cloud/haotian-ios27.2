# haotian 开发约定

- 先读 `board.toml`、`feeds.toml`、`porting.toml` 及 [当前状态](docs/migration/final-audit.md)。所有路径以仓库根目录为准。
- 设备证据限定为 haotian。硬件变更需记录板型、原始提交、时钟或寄存器来源、验证条件和回退办法。保留已有 USB、ADB 和 UEFI 诊断路径。
- 用 `bash scripts/sync-upstream.sh` 取构建源。仅向 `origin` 提交，OOSEX 是通用内核上游。K90 和 Ultra 均属参考。禁止把外仓整棵树合进此仓。
- 一项能力一个提交，附 `Source:` 和完整来源 SHA。更新补丁同步维护来源、ABI、散列、组件计数及测试。不要修改生成目录来代替源补丁。
- 用 `python3 scripts/maintenance.py migration-check`、`bash scripts/patch-audit.sh`、`bash scripts/verify-build.sh` 和 `python3 scripts/public_check.py --history` 复核。目标版本变化另验 `scripts/verify_os.py`。保留 LF 与脚本执行位。
- 真机由设备持有人操作。禁止自动刷写、擦除、格式化、变更槽位或锁定状态。原始日志与专有文件只留本地。报告分别说明主机、构建、QEMU、历史实机和本轮实机证据。
