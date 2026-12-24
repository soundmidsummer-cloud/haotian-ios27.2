# Phase 2 · annibale 对照

- [K90 XNU](https://github.com/iola1999/hackios-xnu-kernel/tree/671bebabf5bdb890cf2b1632554b4c0f33fb8327) k90-port，671bebabf5bdb890cf2b1632554b4c0f33fb8327。[树](k90-index.tsv) 和 [相对旧参考 aca29956 的 165 个提交](k90-changes.tsv)。
- [Mu](https://github.com/iola1999/hackios-mu-silicium/tree/90721af9041bcf8683d12583cc12ba4e4658a48b) k90-port，90721af9041bcf8683d12583cc12ba4e4658a48b。[树](mu-index.tsv)。
- [工作区](https://github.com/iola1999/hackios-redmi-k90-annibale/tree/d04471239083ead4b881995f3273732c1720bea5) main，d04471239083ead4b881995f3273732c1720bea5。[树](top-index.tsv)。gitlink 直接固定上述 kernel，userland a8aad6da9c08d0066ecdf65d6de26584b6804463，TrollStore 4e6559f01e946ec6dc28450afc97588d7c9654d9。Mu 另行取源。

A 通用，B 需适配，C 借鉴流程，D 板级排除，E 本机已有，F 待真机。

|功能|K90 实际路径或行为|haotian|OOSEX common|处理|
|---|---|---|---|---|
|XNU|xnu26/apply.sh 锁 ac9718fb1af618d5ce8678d0dc6e8a58f252216f，series 100 行，合入 xnu/files、xnu26/files|125 个开发线增量|kernel/assemble.sh，12377.121.6|E 不混两套源树|
|UEFI|annibalePkg + DXE + BDS|OpenDuet v0.8.0、RPMh、M31|独立 xnu-uefi|D/E 保留 ADB|
|Loader|xnuloader/loader_04_fault_payload_nvram.inc、05 布局、06 USB、mkpayload.py|XNUP v3，0xB9000000 / 64 MiB|arch/arm64/boot|A 名称校验，D 插槽、复位与驻留布局|
|Adreno 830|xnu/files/bsd/dev/adreno8/ 下的 gmu、hfi、hwsched、smmu、translation、bo、memory、zap 分层|adreno_gen8.c 已有 ITCM/DTCM、CB0/2、HFI 和 HWSCHED|BoardGPU 与 adreno.c|A 固件边界和重叠，B 独立分配池，F 热复位|
|Metal|0123205 旋转纹理及 ce620f8 命令状态|gpu2、Annibale、MiniIOSurface、0109|Arcturus 另一运行时|B 先核对依赖和像素格式，F 真机|
|Wi-Fi|wifi/lx/ath12k/lx_pci.c WCN7850 17cb:1107，LinuxKPI 和 MSI|tools/mk-ath12k-haotian.sh Peach v2 110e，QCC2072 UMAC 与 7850 GCC 路径|通用 Wi-Fi 不含本机总线|D 禁止替换 PCI ID，B 仅通用层|
|Bluetooth|annibale_bt_hci.c 以 hmt 系列加载|brh、TME-L 与 PERI|bt_uart.c|D/E 固件不可互换|
|MHI/PCIe|bsd/dev/mhi/mhi_pcie_power.c 先经 AOSS/QMP 送 PDC，另有 wlfw 和 sleep|wifi_sm8750.c、wifi_sm8750_wlan.c、Linux MHI|没有对应新增|B/F 需本机电源、BAR、MSI 和休眠记录|
|音频|annibale_audio_amp.c、audio_reach、接收器路由|CS35L43、WCD9395、CS40L26、0126 Codec|components/audio|E 保留已对齐部分，D 功放布线|
|功耗|8df78e8 休眠，1e00295 热上限|SCMI/TSENS 和 h167|thermal_core|F 不调高阈值|
|UFS/APFS|annibale_ufshc 的 uic、rw、rpmb 分层，a3bce81 APFS ioctl|只读证据、现有合成 vnode|fs/apfs|B/F IOCTL 需调用方和只读样本|
|CI/CD|common/build.sh、qemu/run-ios.sh、tools/tests、顶层 docker 与 tools/k90auto|macOS 三组件、Linux 验证|workbench|C 独立记录轮次、模拟器终点和哈希|

## 启动和证据边界

Mu_Basecore 子模块 3c9c7b2e211e62d2a954ad760a36fe05adc43aa3，Device-Binaries a1501e0c2e642d6ac0d8f52c85af2a67b75a7799。Platforms/Xiaomi/annibalePkg 的 DXE.inc 依赖 Binaries/annibale 下的 QcomPkg，项目说明复用 dodge。SiliciumPkg/Library/BootManagerLib/BootManager.c 调 XnuLoaderMain。MemoryMapLib 保留 0xf0000000 / 0x03800000。loader-v16 解引用 b85f691fc548980222919dee67eafbc325cb99da（v6..16），loader-v17 解引用 33dcffa431c0af815b239a11bc3660890c765f7c（BootShim 检查、载荷保留区、失败复位）。RELEASE_CLANGPDB/FV/SILICIUM_UEFI.fd 再与驻留 loader、Android boot 结构装配，不能据 head 推断 FD 或复制预编译件。

顶层 docs/progress/2026-10-26-wifi-pcie-survey.md 的配置空间实读和内核宏互证 1107。2026-12-21-sensors-motion-hid.md 记录 motion3..5 多轮 PID、事件及 panic 检查。tools/device_ladder.py 会写设备，recover-loader.py 涉及特定槽位，仅借鉴停止条件和分轮目录，不执行。顶层与内核没有 GitHub 工作流，Mu 有 active_devices.yml。
