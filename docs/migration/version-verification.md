# 24B119 版本核验

[目录条目](https://ipsw.me/download/iPhone19%2C7/24B119/) 作为定位线索。实际核验读取 [Apple 恢复包](https://updates.cdn-apple.com/2026FallFCS/fdde63b6-6de4-4199-a5d4-7ba4e46b758e/iPhone19,2,iPhone19,3,iPhone19,7_27.2_24B119_Restore.ipsw) 的指定成员，未将镜像或成员上传。文件 SHA256 见 [profile](../../profiles/os/ios-27.2-24B119/profile.toml)。

|证据|实际读数及含义|
|---|---|
|BuildManifest / SystemVersion / Restore|27.2、24B119。支持 iPhone19,7。DeviceMap 的 v64sap、BDID 0x12、CPID 0x8160 对应 BuildIdentity|
|DeviceTree.v64sap.im4p|69,584 字节，根 model iPhone19,7，compatible 含 V64sAP、iPhone19,7、AppleARM。只用作目标身份依据，SM8750 地址仍由 haotian 定义|
|kernelcache.release.v6x-pandia|24,013,518 字节。核对树与内核缓存的 Apple 清单 SHA384，再从本地解包文件读出 Mach-O|
|内核类型|78,675,968 字节。外层 MH_FILESET 的 subtype 0xc000000c。LC_FILESET_ENTRY 的 com.apple.kernel 位于 32768，内部 MH_EXECUTE subtype 0xc0000002，低 24 位为 arm64e|
|内核版本字符串|Darwin 27.2.0，xnu-13432.42.3~28/RELEASE_ARM64_T8160|
|移植基线|OOSEX `kernel/UPSTREAM` 和 K90 xnu26 指向 12377.121.6。上游 `build.config.darwin27` 和 `darwin/userland/inj26.sh` 有 24B119 选择逻辑。该配置无法证明全部私有接口兼容|
|启动交接|XNULOADER v3、haotian 窗口 0xB9000000 / 0x04000000、secondary-entry 和 Aff2 核拓扑。基线打包使用 cpus=8、rd=md0、ufs_probe=4、root_apfs 及 SCMI、温控、触摸和 GPU 选项。不能把 23G90 参数组合当作目标默认值|

`python3 scripts/verify_os.py` 检查上游配置。附加 `--ipsw <私有IPSW或按原路径提取的目录> --kernel <解包的内核fileset>` 时验证来源、摘要、版本和架构。本轮验证通过。再加 `--require-native` 时因内核版本不符拒绝通过，这个选项只检查版本必要条件。系统文件的散列校验不代替全包签名认证。

使用匹配的 Apple DeviceTree 在仓库外生成 7,976 字节 IDNT 和 101,376 字节 XNULoader，均只作本地构建验证。公开 CI 没有该私有身份。后续要单独验证 dyld、用户态 ABI、共享缓存、IOKit selector、图形和音频服务。`pack-darwin26-boot.sh` 明确拒绝将旧包改标为 24B119。
