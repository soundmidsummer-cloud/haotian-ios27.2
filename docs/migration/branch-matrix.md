# 分支与补丁重放

GitHub 远端 6 分支，0 个 tag。cache 是本地旧克隆的历史引用，不能当作当前远端。独有一栏对远端排除其余五支，对 cache 排除全部远端。未入指无法从 haotian/dada-network 到达的提交数。三组重放依次是 kernel、OpenCore、UEFI，分母为实际发现数量。⚠ 后是首个冲突序号。

|引用|提交|可达|独有|未入|按原 pin 顺序应用|
|---|---|---:|---:|---:|---|
|haotian/dada-network|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|428|28|0|125/125 / 8/8 / 2/2|
|haotian/dada-network-uim-als|b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f|401|1|1|105/105 / 8/8 / 2/2|
|haotian/evidence-h83-h85|151b693c37fd29396441548b1dfc39c2b9e41912|69|0|0|1/1 / 3/5 ⚠ 0004 / —|
|haotian/legacy-patches|c20a11d7c97386dbccdadf7e639e66157c554483|63|0|0|1/1 / 3/5 ⚠ 0004 / —|
|haotian/phase1-shell-bringup|e889a394c843e1c0251a82bd65e1e234057fcbfc|365|0|0|91/91 / 8/8 / 2/2|
|main|4a961bace6a6789be2a7839ebaefd165b11b67bf|137|2|2|40/41 ⚠ 0067 / 7/7 / —|
|cache/heads/haotian/h153-integration|85931968171a33ff4e89fe9046b0669935b717ce|289|1|1|81/81 / 9/9 / —|
|cache/heads/haotian/h158-metal-adb|94399ccc67d0a8cd6ac87a8bd33db63d10885ad4|299|2|2|82/82 / 8/8 / 2/2|
|cache/heads/haotian/h165-adb-ci|836ee7a3105f7cca978a658b32e5c015d5742b91|319|6|6|88/88 / 8/8 / 2/2|
|cache/heads/haotian/h167-power|ffa58c8843080c6a35b8efb2941fd18a254c9b5e|320|7|7|89/89 / 8/8 / 2/2|
|cache/heads/haotian/hwsched-h146|4a961bace6a6789be2a7839ebaefd165b11b67bf|137|0|2|40/41 ⚠ 0067 / 7/7 / —|
|cache/heads/main|4a961bace6a6789be2a7839ebaefd165b11b67bf|137|0|2|40/41 ⚠ 0067 / 7/7 / —|
|cache/local/haotian-dev|e33f188b0715b19dd1eb4b17691a07e92607e21d|18|0|0|— / 1/1 / —|
|cache/local/haotian/evidence-h83-h85|151b693c37fd29396441548b1dfc39c2b9e41912|69|0|0|1/1 / 3/5 ⚠ 0004 / —|
|cache/local/haotian/h153-integration|85931968171a33ff4e89fe9046b0669935b717ce|289|1|1|81/81 / 9/9 / —|
|cache/local/haotian/h158-metal-adb|d036b668f4d59c049b2d8f78448b7148a012aae7|298|1|1|82/82 / 8/8 / 2/2|
|cache/local/haotian/h165-adb-ci|836ee7a3105f7cca978a658b32e5c015d5742b91|319|6|6|88/88 / 8/8 / 2/2|
|cache/local/haotian/h167-power|ffa58c8843080c6a35b8efb2941fd18a254c9b5e|320|7|7|89/89 / 8/8 / 2/2|
|cache/local/haotian/legacy-patches|c20a11d7c97386dbccdadf7e639e66157c554483|63|0|0|1/1 / 3/5 ⚠ 0004 / —|
|cache/local/haotian/phase1-shell-bringup|2ceeb659f98de0e12fc5a8e422a8a02ceafcab6c|313|0|0|87/87 / 8/8 / 2/2|
|cache/local/haotian/round-2026-11-28|d0c2b0dfd5d570f31d723e439b82825786de4a7d|57|0|0|1/1 / 3/5 ⚠ 0004 / —|
|cache/local/main|4a961bace6a6789be2a7839ebaefd165b11b67bf|137|0|2|40/41 ⚠ 0067 / 7/7 / —|

[全部提交与修改路径](legacy-commits.tsv) · [独立 index 的基线、结果树和首个失败](branch-replay.tsv)

- main 的两个独立提交 c84c42e、4a961ba 分别涉及 0067 与 mkxpc.c。0067 与开发线同名同内容，main 缺前置补丁。开发线的 mkxpc.c 另有 936 行增加和 32 行移除，不用早期上传版覆盖。
- legacy-patches、evidence-h83-h85、phase1-shell-bringup 已在开发线历史中。早期 USB 实验与当前 0008 不叠加，旧 APFS 补丁保留为档案。
- b4e3233 独立的 0106 修改 WDS、UIM、FRPC、SSC 和 workbench，跟主线 0106 安全关停补丁编号冲突。单独提取传感器文件校验和测试，网络状态机及 UI 变更等待逐段重基。
- 本地 h153、h158、h165、h167 含 10 个远端不可达提交，涉及双环 DMA、驻留 ADB、桌面采样、功耗和回归测试。h158 本地与缓存远端头不同。保留完整历史，另核对 0089/0090 与现有 Wi-Fi、MPSS 和调频逻辑的冲突。
