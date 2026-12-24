# 补丁与 ABI

[逐补丁表](patches.tsv) 收录 145 个原有文件，记录原提交、内容校验、目标、触及 ABI 范围与路径。范围按补丁真实目标文件标记，仅作审查入口。XNU 队列按 12377.121.6 约束，不能作为另一个内核的 ABI 证明。OpenCore 锁 4a434f86，UEFI 锁 34f62f9b，Metal 使用各构建器的源版本。活跃队列和新增补丁以 manifests/queue.json 为准。

在 af2c28996adea7dabcc63fe323a8170e1e8b9dd3 顺序 git apply --cached，前 39 个成功，kernel-0041 在 drivers/iokit/BoardGPU.cpp 第 1868 行上下文失败，后续未判定。旧 pin 重放生成树 2c5c29e31cf986d7833a192bf3a1285003a79637。基线保留，不允许用整文件覆盖解决冲突。后续比较必须检查 XNU 结构布局、用户态方法签名、Loader 载荷窗口以及对应架构构建。
