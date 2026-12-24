# Phase 0 · Xiaomi 15 Pro

来源 https://github.com/soundmidsummer-cloud/haotian-hakios ，固定点 3a1cf607afc3fe6dedc0754f9638b381fc4186c1。读取远端 HEAD、全部 heads 和 tags，执行 git remote -v、branch -a、tag -l、log --all --graph --decorate、log --all --oneline、status。只在隔离副本检出，初始 main 干净。工作中远端从 9fa9aa2 前进到 3a1cf60，按后者冻结本次审计。远端 431 个提交，与本地旧引用合计 441 个，覆盖本次全部 Actions head SHA。

[分支矩阵](branch-matrix.md) · [功能与证据](feature-matrix.md) · [构建历史](build-history.md) · [所有提交](legacy-commits.tsv)

对每个不同分支头读取树和 upstream.lock，在独立 Git index 按文件名顺序重放三个队列。开发线有 125 个 kernel 补丁（无 0005）、8 个 OpenCore 和 2 个 UEFI，另有 4 个 gpu2 和 2 个 Annibale 补丁，后两组由专门的 Metal 构建处理。档案目录不进自动队列。旧开发系统包含 XNU 12377.121.6 记录和 Darwin 26 用户态构建路径，启动成功的记录不覆盖目标 24B119。

本地 history.bundle 已经 git bundle verify，SHA256 446141e07b5c99eb77046f396402f3593aeaeac166a3c5b131c58358fca41a5b。完整证据包括 uefi/build 的两个安装 ZIP、uefi/logs、docs/assets、设备诊断和本地分支，只保留在本地历史中。公开迁移使用无父提交的干净源码快照与 SHA 对照，避免把旧对象一起推送。设备树、补丁和构建器均取自 haotian。原工程的 NOTICE、UEFI 文件级许可和第三方标头须保留。
