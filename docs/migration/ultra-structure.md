# Phase 3 · 只参考工程结构

https://github.com/Chiron525/ios-27.2-on-xiaomi15ultra main，Git SHA-256 2c940f8043ec34350c9d5ebba880fb47cab6e632787fec685e209bd414b366f2。该库采用 UniXNU 设备包。AGENTS.md 记录输入隔离和交付规则，board.toml 分板、内核、ADT、IPSW 等段，feeds.toml 分 source 与 reference，porting.toml 按 area 管理。profiles/os/ios-27.2-24B119 分 ABI、configs 与 XNU series。根 configs、dts、soc、kits、package、patches、scripts、uefi、userland 及 docs 各自保留范围。实际仅 .github/workflows/porting-record.yml，运行 Ubuntu 上的 TOML、JSON、Python 和 Bash 检查，不能据此推断 macOS 构建成功。

本工程选择 haotian 根目录 DTS 与 OOSEX tools/device.py 合同，设备 TOML 仅索引单一实体，OS profile 与旧系统构建分开。按提交追踪外部来源，文档分审计、硬件、构建与验证。未导入 Ultra 的文件、标识依据、地址、配置、测试数字、镜像、清数据步骤或槽位策略。
