# Phase 4 · 迁移次序

1. P0 保护 [完整历史](source-audit.md) 和本地 bundle，核对远端未前进。公开仓库从 3a1cf607afc3fe6dedc0754f9638b381fc4186c1 的源码单独建根，不推旧对象、缓存、原日志、安装包、截图与下载固件工具。只发布经过检查的文档和提交映射。
2. P0 保留 board.dts、soc.dtsi、uefi/repo、两条 OpenDuet 路径、Loader、APFS、SMMU、GPU、触控、音频振动、无线、基带、传感、电源与用户态。引入 b4e3233 的传感器暂存和测试，保留 h167 诊断能力。UIM、功耗和旧版驻留路径逐项隔离，不用有冲突的旧补丁替换开发线。
3. P1 在原 pin 回移 e6bc7ddb 和 workbench。GPU 0041 阻塞 common 全量升级，按 [上游决策](upstream-adoption-plan.md) 处理。
4. P1 按 [K90 决策](k90-adoption-plan.md) 补上 GPU 解析和载荷校验，先用主机验证，WCN7850、BDS、功放和板级供电排除。
5. P1 引入锁、来源表、冲突与回滚流程。保留 macOS XNU、UEFI 和 Loader 构建与 Ubuntu 验证，取消网络取专有输入。仅分发允许的源码包。24B119 须单独检查系统与 ABI，23G90 的构建不能替代它。
6. P2 同版真机证据由持有人提供，按 USB、启动、存储、图形、无线、音频、传感与热控分轮，任何分区操作不进入自动化。
