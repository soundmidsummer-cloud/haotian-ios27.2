# 提交来源对照

新仓库从原仓库固定点 `3a1cf607afc3fe6dedc0754f9638b381fc4186c1` 的源码快照建立独立根提交，不共享旧 Git 对象，也不重写旧仓库。旧仓库全部 heads、tags 与本地缓存引用保存在本地 bundle（SHA256 `446141e07b5c99eb77046f396402f3593aeaeac166a3c5b131c58358fca41a5b`）。每条提交的 `Source:` 尾注记录来源 SHA；下表按提交顺序展开。

|新提交|内容|来源|
|---|---|---|
|`07f0702a324c5ba763a8be7b6fa73b1097d9d121`|Import haotian source and preserve the verified OpenDuet USB recipe without device logs|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`755d6618dfdad2452fbc5ec01c0a9b52c6b0c39b`|Recover independent SSC staging and negative tests from the UIM branch|b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f|
|`3bae50b65856afa490cb3517b3cb8474c07ee351`|Retain h167 diagnostics and isolate alternative power, fence and modem patches|ffa58c8843080c6a35b8efb2941fd18a254c9b5e / b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f|
|`8097bc2ad155fc9ad1f422676427c9e611b8d021`|Record branch, build, ABI and reference audits with the migration plan|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / af2c28996adea7dabcc63fe323a8170e1e8b9dd3 / 671bebabf5bdb890cf2b1632554b4c0f33fb8327|
|`e90ccbef5bffc7b3f147589beb8b2bb3ea551307`|Activate the bounded GPU fence trace and restore read-only desktop checks|efbf1dab0be6682b31797dc3305c14d9d3895ea2 / ffa58c8843080c6a35b8efb2941fd18a254c9b5e|
|`4cfa0709a0e389dadb1c170b3eeb6abe1cd93fb3`|Backport external board discovery for imported tools and both workbench tests|oosexgang/hakios-xnu-kernel@e6bc7ddbd060034c4f5cd3bca089a9dca091edcf|
|`980ac5a48029f6f866b60b2e2150039995c94457`|Validate GMU reservations and ZAP load ranges before using GPU firmware|iola1999/hackios-xnu-kernel@671bebabf5bdb890cf2b1632554b4c0f33fb8327|
|`ab46960fc92323f34b7f8e0023bceb805c685100`|Require unambiguous XNUP names, lengths, padding and terminators|iola1999/hackios-xnu-kernel@671bebabf5bdb890cf2b1632554b4c0f33fb8327 xnuloader/mkpayload.py|
|`4f79ce1bbcadb651ce6f851282351407d0cce97d`|Lock board provenance, gate all patch queues and add isolated synchronization trials|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / af2c28996adea7dabcc63fe323a8170e1e8b9dd3 / 671bebabf5bdb890cf2b1632554b4c0f33fb8327|
|`121d23a13a60492bc3099256850a2b2b1ab110e7`|Run haotian macOS components, host checks, QEMU and source packaging without vendor downloads|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`fff6849be43945d0e6394d5cb5a35efcb85cf52d`|Verify archived UEFI hashes only against an explicit local archive and forbid public copies|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`5b340b5ac2f761f21bee4416a1b2f0decbc2a63f`|Verify V64sAP 24B119 fileset metadata and prevent 23G90 package relabeling|Apple iPhone19,2,iPhone19,3,iPhone19,7_27.2_24B119_Restore.ipsw / manifest 0334b9eaa90fc2486186b7c2c329d62bebdb6a9d398f62837fc719fe4f576631; port 3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`958d55d21dda3a50b37d4acbdd43328eadf4e997`|Respect firmware minimum performance levels in the dynamic SCMI governor|haotian 3a1cf607afc3fe6dedc0754f9638b381fc4186c1 on f6255b626910bede2f147b91f763af359119fd9f. New regression exercises firmware-reported limits.|
|`9c60744364a36dbe70da13cf83090565e6948a3b`|Build separate 24B119 modules, ADB loader and run SM8750 driver simulations|OOSEX f6255b626910bede2f147b91f763af359119fd9f, haotian 3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`8cff6b3acb13243d687c0f0304b39ce91e9c0e07`|Restore executable mode for the UEFI header generator on clean Linux clones|3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`8ce6b7f82319b595607ec02f35cbc7ea02c96d23`|Pass each input before the variable architecture list in Apple lipo|9c60744364a36dbe70da13cf83090565e6948a3b / OOSEX f6255b626910bede2f147b91f763af359119fd9f|
|`29a44e4d2676f569b6d44a23672f4f39f784fb22`|Verify all 17 auxiliary patches and export reviewed replay trees outside the device repo|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / ffa58c8843080c6a35b8efb2941fd18a254c9b5e / b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f / af2c28996adea7dabcc63fe323a8170e1e8b9dd3|
|`354c112cd8c34f799c18e5e77cfaccfedaec7bea`|Check unified artifact provenance, component equality and both QEMU shell reports|fff6849be43945d0e6394d5cb5a35efcb85cf52d / ffa58c8843080c6a35b8efb2941fd18a254c9b5e|
|`3f1dc9cf2a826591e96cc0c3dbb35103036a127a`|Check historical OpenDuet USB evidence offline without emitting log lines|83c0ab9b751c1d066971ae01d1d3620c6f0429e0 / 3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`5fad87b19b0333754a4074dbb469edc6107d483f`|Replay both verified arm64e OpenDuet paths locally on QEMU virt|fff6849be43945d0e6394d5cb5a35efcb85cf52d / 3a1cf607afc3fe6dedc0754f9638b381fc4186c1|
|`39538d713c217c25e8afcfc9e1e6e129d061116b`|Use local GPU pins and verify the separate haotian ADB loader before A/B assembly|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / ffa58c8843080c6a35b8efb2941fd18a254c9b5e|
|`3dd3f2d24b01a176fc1161ae2fdfb95bf2162749`|Recover the SPMI register reference as an offline transcript checker|83c0ab9b751c1d066971ae01d1d3620c6f0429e0|
|`9764a45ee8b56e36524204c348c72c2b28039ae9`|Drop historical display cell metadata from board comments and guard new sources|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / original board blob 3997b5b2bc42d1b7834ebc434c748636bcc3d6de|
|`e1b6886575946572ac3eefcf08534297b15d0867`|Cross-build the arm64e Metal stack on the Intel macOS pool with dynamic Homebrew paths|3a1cf607afc3fe6dedc0754f9638b381fc4186c1 / fff6849be43945d0e6394d5cb5a35efcb85cf52d|

## 原仓库引用固定点

|引用|提交 SHA|
|---|---|
|`refs/archive/heads/haotian/h153-integration`|`85931968171a33ff4e89fe9046b0669935b717ce`|
|`refs/archive/heads/haotian/h158-metal-adb`|`94399ccc67d0a8cd6ac87a8bd33db63d10885ad4`|
|`refs/archive/heads/haotian/h165-adb-ci`|`836ee7a3105f7cca978a658b32e5c015d5742b91`|
|`refs/archive/heads/haotian/h167-power`|`ffa58c8843080c6a35b8efb2941fd18a254c9b5e`|
|`refs/archive/heads/haotian/hwsched-h146`|`4a961bace6a6789be2a7839ebaefd165b11b67bf`|
|`refs/archive/heads/main`|`4a961bace6a6789be2a7839ebaefd165b11b67bf`|
|`refs/archive/local/haotian-dev`|`e33f188b0715b19dd1eb4b17691a07e92607e21d`|
|`refs/archive/local/haotian/evidence-h83-h85`|`151b693c37fd29396441548b1dfc39c2b9e41912`|
|`refs/archive/local/haotian/h153-integration`|`85931968171a33ff4e89fe9046b0669935b717ce`|
|`refs/archive/local/haotian/h158-metal-adb`|`d036b668f4d59c049b2d8f78448b7148a012aae7`|
|`refs/archive/local/haotian/h165-adb-ci`|`836ee7a3105f7cca978a658b32e5c015d5742b91`|
|`refs/archive/local/haotian/h167-power`|`ffa58c8843080c6a35b8efb2941fd18a254c9b5e`|
|`refs/archive/local/haotian/legacy-patches`|`c20a11d7c97386dbccdadf7e639e66157c554483`|
|`refs/archive/local/haotian/phase1-shell-bringup`|`2ceeb659f98de0e12fc5a8e422a8a02ceafcab6c`|
|`refs/archive/local/haotian/round-2026-11-28`|`d0c2b0dfd5d570f31d723e439b82825786de4a7d`|
|`refs/archive/local/main`|`4a961bace6a6789be2a7839ebaefd165b11b67bf`|
|`refs/remotes/legacy/haotian/dada-network`|`3a1cf607afc3fe6dedc0754f9638b381fc4186c1`|
|`refs/remotes/legacy/haotian/dada-network-uim-als`|`b4e3233ebf3cb70cc2dcddd34c6ba83436b9e77f`|
|`refs/remotes/legacy/haotian/evidence-h83-h85`|`151b693c37fd29396441548b1dfc39c2b9e41912`|
|`refs/remotes/legacy/haotian/legacy-patches`|`c20a11d7c97386dbccdadf7e639e66157c554483`|
|`refs/remotes/legacy/haotian/phase1-shell-bringup`|`e889a394c843e1c0251a82bd65e1e234057fcbfc`|
|`refs/remotes/legacy/main`|`4a961bace6a6789be2a7839ebaefd165b11b67bf`|

## 启动与构建来源摘录

- `board.dts` / `soc.dtsi`：原 `haotian/dada-network` 设备描述，当前 `board.dts` 已移除早期注释中的显示屏 cell 标识，旧 blob 仍在首个提交历史中。
- UEFI 与驻留 ADB Loader：`uefi/repo` 为 OOSEX `xnu-uefi@34f62f9b` 快照，加 `uefi/patches/0001..0002` 与 `boot/uefi-loader/haotian-multicore.patch`；构建入口 `uefi/build.sh`、`boot/uefi-loader/build.sh` 保留。
- XNU、XNULoader：锁 `upstream.lock` 的 `f6255b626910bede2f147b91f763af359119fd9f`，应用 `manifests/queue.json` 队列；129 个内核补丁、8 个 OpenCore 补丁和 2 个 UEFI 补丁。
- K90 回移：`iola1999/hackios-xnu-kernel@671bebabf5bdb890cf2b1632554b4c0f33fb8327` 的 ZAP/GMU 校验和 XNUP 名称校验，见 `k90-adoption-plan.md`。
- 上游回移：`oosexgang/hakios-xnu-kernel@e6bc7ddbd060034c4f5cd3bca089a9dca091edcf` 的外部设备包发现及 workbench 两个测试。
- 设备树 cell 标识清理：`9764a45` 移除当前源码注释中的标识；`board.dts` 旧 blob `3997b5b2bc42d1b7834ebc434c748636bcc3d6de` 仍存在于首个提交历史中，详见 `licenses.md`。
