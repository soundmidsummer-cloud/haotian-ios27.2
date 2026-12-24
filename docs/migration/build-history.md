# 原工程构建证据

快照 2026-12-24T12:30:45+00:00。GitHub API 返回 805 条 [运行](actions.tsv) 和 538 条 [产物元数据](artifacts.tsv)。digest 来自服务端，未逐包下载。运行 ID 属于原仓库，不能转移为新仓库成功标记。运行中的状态保留在快照中。

|分支|成功|失败|取消|其他或在途|最近一次成功 kernel|
|---|---:|---:|---:|---:|---|
|haotian-dev|3|0|0|0|46814543958|
|haotian/dada-network|89|46|20|3|51564075162|
|haotian/dada-network-uim-als|2|1|0|0|—|
|haotian/evidence-h83-h85|7|0|0|0|—|
|haotian/h153-integration|5|0|0|0|50484513629|
|haotian/h158-metal-adb|4|1|0|0|50567439538|
|haotian/h165-adb-ci|13|1|7|0|50613698009|
|haotian/h167-power|5|0|0|0|50616347178|
|haotian/legacy-patches|8|0|0|0|—|
|haotian/phase1-shell-bringup|421|57|1|0|50960918001|
|haotian/round-2026-11-28|3|0|0|0|—|
|main|77|27|4|0|47815109382|

## 逐作业复核

|运行|源码|证据|
|---|---|---|
|[51584719596](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/51584719596)|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|159435166389 uefi in_progress、159435166653 xnuloader in_progress、159435166735 device-metal queued、159435166831 xnu in_progress|
|[51576652287](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/51576652287)|9fa9aa2599ca375b2a94a322470d7d88e264f2ba|159408200191 uefi success、159408200469 xnuloader cancelled、159408200527 xnu success、159408200718 device-metal success、159420219570 boot-payload skipped、159420221125 device-pack skipped|
|[51564075162](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/51564075162)|c3c112649ff6e7efec5e6733ef88e27373d93192|159366159371 xnu success、159366159758 device-metal success、159366159801 xnuloader success、159366159844 uefi success、159379013063 boot-payload success、159379663529 device-pack success|
|[51250254006](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/51250254006)|b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f|158307634941 xnu success、158307635347 xnuloader success、158307635456 uefi success、158307635623 device-metal cancelled、158317304860 boot-payload success、158317865432 device-pack skipped|
|[50960918001](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/50960918001)|e889a394c843e1c0251a82bd65e1e234057fcbfc|157322870205 xnuloader success、157322870743 xnu success、157322870912 uefi success、157326005432 boot-payload success|
|[50616347178](https://github.com/soundmidsummer-cloud/haotian-hakios/actions/runs/50616347178)|ffa58c8843080c6a35b8efb2941fd18a254c9b5e|156183946755 uefi success、156183946957 xnuloader success、156183946987 xnu success、156185546532 boot-payload success|

51576652287 的 Loader 和 51250254006 的 Metal 被取消，不能据此诊断编译错误。后者的内核、UEFI、Loader、payload 都成功。50616347178 证明有未进主线的编译成果。旧 kernel-macos.yml 先由 macOS 生成三个组件，再由 Ubuntu 装配并跑 QEMU 可行性检查。要分别读模拟器终止里程碑和打包结果。pack-darwin26-macos.yml 通过 gdown 拉固件，新 CI 必须断开这条路径。
