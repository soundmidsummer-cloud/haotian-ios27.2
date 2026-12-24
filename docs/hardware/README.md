# 板级约束及证据强度

本轮没有设备操作。详细路径、历史轮次和来源提交见[矩阵](../migration/feature-matrix.md)。原始数值仅以 haotian DTS、补丁、配置及本机证据为准。

|模块|已保留及本轮读数|仍需实机判定|
|---|---|---|
|UEFI / USB|[冷启记录](../../uefi/PORT_STATUS.md) 的 RPMh、SPMI 与 M31 已用离线分析器复核。两种 OpenDuet 在 QEMU 运行|重复冷启，repeater 需主动打开的路径，USB3，异常恢复|
|Adreno 830|从本地旧构建目录对照 ZAP、GMU、SQE、AQE 的长度与散列，并用生产解析器测试。0129 检查预留和加载段重叠。旧 HWSCHED、MiniIOSurface、VA/IOVA、SMMU 与 OOM 改动保留|旧版有提交记录，帧呈现、堆拒绝恢复、跨进程零拷贝、长时内存回收和温控仍需测|
|WCN7861 / 蓝牙|保留 FastConnect 7900、PCIe/MHI、AOSS/PDC、PERI、时钟、原生模式及 ath12k。无线侧本机 17cb:110e，K90 17cb:1107。BT 固件按原板区分 PERI 与主控制器|2.4/5 GHz、重连、休眠唤醒、中断和蓝牙并发|
|音频及振动|CS35L43、WCD9395、ADSP/SPF、CS40L26A、GPIO/I2C/SPMI。旧物理振动有真机记录。保留驱动和用户态路由|输入输出切换、通话音频、振动波形和异常停机|
|显示及传感器|背光、触摸、前后 ALS、SSC 及分支暂存校验。自动亮度用户态已单独编译|前后台亮度、遮挡、转屏、传感器数据与触点对齐|
|电池与热控|BQ27Z561、SCMI、温控保留。0130 回填固件报告下限。热控主机稳态样本关闭启动宽限，设备默认值保持不变|可靠读数、充电状态和持续负载降频。没有提高上限|
|存储|保留 UFS 接管、APFS、读路径及旧实验|仅验证只读，不测试写路径与分区操作|
|蜂窝及定位|保留 MPSS、UIM、WMS、VOICE 与 LOC。旁支 0106 独立存放|SIM 识别与被动状态、GNSS 时间及稳定性，不记录号码或位置|

## 私有输入

清单按文件名检查本地暂存区，运行时布局由驱动定义。Peach 侧从 UFS LUN4 的 `/image/peach/` 读取 amss20.bin、phy_ucode20.elf、aux_ucode20.elf、bd_o2.elf 和 regdb_xiaomi.bin。驱动路径、板级校准及供电时序不得从 K90 套入。ADSP、MPSS 的 MDT 与匹配拆分段应保持同一版本，校准与持久化配置从同一台设备本地提取。只验证文件存在不能说明固件适配。

只把去标识化结论写入报告。固件、私有配置、Apple 设备树及其生成的身份、原始日志和含私有输入的镜像不得进入提交、Actions Artifact 或公开 Release。
