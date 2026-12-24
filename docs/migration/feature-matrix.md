# 设备成果

路径用 Git pathspec，SHA 是该组文件最后变更。CI 栏按同一提交关联运行，顺序重放结果见分支矩阵。H 编号来自原库 docs/EVIDENCE.md 和 docs/REGRESSION_MATRIX.md。都没有本轮新机测。

|模块|路径|分支|SHA|编译和检查运行|历史证据与边界|迁移与更新|
|---|---|---|---|---|---|---|
|主板 DTS 与 SM8750|board.dts soc.dtsi|haotian/dada-network|f54c04b9e2f40301b8e8fa988231ecfd95d2381b|49081068808 failure, 49081068804 success|H-01..17，保留源树核对过的地址和 DCS 亮度范围|保留主线，旁支见下|
|OpenDuet USB2 / SPMI / RPMh|uefi/patches uefi/repo|haotian/dada-network|845e2b59dbf065430457300fb892fa6368e329bc|50564966337 success, 50564966325 success|cold2 日志有 5 次 LDO、repeater 0x8080、PHY 和 ADB，未走 repeater 写入及 USB3|保留主线，旁支见下|
|OpenCore 双启动和 USB|patches/opencore-*|haotian/dada-network|915cbebce540ea567f109476fe4c2591922b525b|50265933096 success, 50265933016 success|H-35/47/79，不能与另一条 FD 链混用|保留主线，旁支见下|
|Loader / PAC / SMP|boot/xnuloader patches/kernel-0037*|haotian/dada-network|8c2bd489335568f53d758b882cb6e00000e5b75b|50490142876 success, 50490142855 success|H-81/94/142，按旧 arm64e 与 payload 合同保留|保留主线，旁支见下|
|APFS 与 UFS|patches/kernel-0017* patches/kernel-0042* patches/kernel-0059* patches/kernel-0060*|haotian/dada-network|cd7d1965b5e79751c88e0509ce310263b6894f5c|49118638662 success, 49118638642 success|H-129..132 和视频读通，不推定写安全|保留主线，旁支见下|
|GPU 固件与 IOVA/SMMU|patches/kernel-001[0-6]* patches/kernel-0077*|haotian/dada-network|0861397fce5c2ba44b5565d51dd383f0ac9820b0|50017745872 success, 50017745837 success|H-119..128，H-143..146，保留 ZAP/GMU/SQE/AQE 本地装配|保留主线，旁支见下|
|Metal / Turnip / Mesa|patches/gpu2 patches/annibale scripts/build-annibale-metal.sh|haotian/dada-network|6a8932575d9ebfc31254cbe381c7da8d723bf8be|51506849980 failure, 51506849913 success|视频有 GPU 提交及堆拒绝，未证完整 Metal|保留主线，旁支见下|
|MiniIOSurface 与 OOM|patches/kernel-008[46]* patches/kernel-0109*|haotian/dada-network|b8c656f1a488bbea4fd0a41544f04d5dc5ece5b9|51336494243 success, 51336494193 cancelled|保留共享映射、VMGO 和 256 MiB keep 限制，零拷贝稳定性未验|保留主线，旁支见下|
|触控与显示|patches/kernel-0008* patches/kernel-0066*|haotian/dada-network|7d96b1045531edbe7616c53a42f3c8638ea092f6|49303834242 success, 49303834120 success|H-110/115..117，DPU 翻转需关控制台后复测|保留主线，旁支见下|
|蓝牙 PERI / AOSS / PDC|patches/kernel-003[1-6]*|haotian/dada-network|f54c04b9e2f40301b8e8fa988231ecfd95d2381b|49081068808 failure, 49081068804 success|H-141 复位与枚举，未证明全协议|保留主线，旁支见下|
|WCN7861 / MHI / PCIe / ath12k|patches/kernel-0089* patches/kernel-0097* patches/kernel-0126*|haotian/dada-network|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|51584719634 queued, 51584719596 queued|110e 路径有固件和模式选择，0126 恢复原生模式，5 GHz 待测|保留主线，旁支见下|
|音频 ADSP / CS35L43 / WCD9395|patches/kernel-0088* patches/kernel-0113* patches/kernel-0126*|haotian/dada-network|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|51584719634 queued, 51584719596 queued|H-133 识别，Codec 通道及录音路由待验|保留主线，旁支见下|
|CS40L26A / SPMI / I2C|patches/kernel-0029* patches/kernel-0030* patches/kernel-0085*|haotian/dada-network|4dd06af61e5a5514730d50ed937060015c0d67a0|50577770052 success, 50577770026 success|H-134..137 物理振动有历史证据，系统级路由另验|保留主线，旁支见下|
|温控 / SCMI|patches/kernel-0079* patches/kernel-0101*|haotian/dada-network|d37ce647851d44be14ddc3294d1e9de425e65f30|51214526028 failure, 51214525710 success|H-100..105，长期稳态及 h167 分支待测|保留主线，旁支见下|
|电量 / 充电|patches/kernel-0104*|haotian/dada-network|944f6a0011f820e42e1b9eed03dcf7bc5f09472f|51235647727 failure, 51235647480 success|BQ27Z561 读数路径，充电策略未证|保留主线，旁支见下|
|SSC / ALS / 自动亮度|patches/kernel-0103* patches/kernel-0110* patches/kernel-0125*|haotian/dada-network|9fa9aa2599ca375b2a94a322470d7d88e264f2ba|51576652287 failure, 51576652064 success|前后 ALS 匹配和亮度控制需测，分支另有输入暂存|保留主线，旁支见下|
|基带 / SIM / 短信 / GNSS|patches/kernel-009[0146]* patches/kernel-0111* tools/inject_cellular.m|haotian/dada-network|9fa9aa2599ca375b2a94a322470d7d88e264f2ba|51576652287 failure, 51576652064 success|MPSS、WMS、VOICE、LOC 请求路径，未证通话定位|保留主线，旁支见下|
|用户态及启动装配|tools/mkxpc.c scripts/pack-darwin26-boot.sh|haotian/dada-network|9fa9aa2599ca375b2a94a322470d7d88e264f2ba|51576652287 failure, 51576652064 success|H-93 和视频 PID1，iOS 26 注入与 27.2 ABI 分开|保留主线，旁支见下|
|CI / QEMU|.github/workflows scripts/qemu_boot_test.py|haotian/dada-network|ce535dada6dad2ca49829241b480f9a92eff982c|51556873608 success, 51556873523 success|可行性测试，检查停止级别，不代表真机启动|保留主线，旁支见下|
|独立增量|scripts/haotian_sensors.py patches/kernel-0106-haotian-uim-frpc.patch|legacy/haotian/dada-network-uim-als|b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f|见逐作业表|未验本轮硬件|传感器暂存可独立使用，驱动需重基|
|独立增量|tools/phase8 scripts/test-power.py|refs/archive/heads/haotian/h167-power|ffa58c8843080c6a35b8efb2941fd18a254c9b5e|见逐作业表|未验本轮硬件|诊断和功耗测试可分离，功耗参数不可直接覆盖|
