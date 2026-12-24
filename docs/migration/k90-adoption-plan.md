# K90 采纳边界

参考 https://github.com/iola1999/hackios-xnu-kernel @ 671bebabf5bdb890cf2b1632554b4c0f33fb8327，原 LICENSE 为 APSL 2.0，另见 NOTICES.md。下列为候选代码源，按本机接口修改。来源文件最后修改提交如下。

|来源|硬件依赖|适配及验证|
|---|---|---|
|c3bc15a7a4bf09728892ee3892e16a285d0710c5 adreno8_zap.c|Adreno 830 ELF32 ZAP|保留本机 FDT carveout，拒绝 PT_LOAD 重叠，测试相邻与交叉区间|
|5fbfda6b26c7d9411db11943627a245041d1ca96 adreno8_wire_private.h|GMU 四字头、ITCM/DTCM 和 DRAM|在页表分配前验证完整记录、预留覆盖、顺序与对齐，复用 haotian 区间|
|aec1d45db8bb36ff07366f15b761e749cb42b3b0 xnuloader/mkpayload.py|XNUP 16 字节名称|双向拒绝空名、内嵌 NUL、截断、重复和损坏终止项，测试正常回读|

无线保留既有 Linux v7.0.14 与 UniXNU f6bf561f92cc42761bdd417fce1d53fe1db9477c。K90 的 UniXNU 1846d2db2bc0adba9ce5a3de7283a958544ef94c、AWDL 接口、WCN7850 MSI 分配和低功耗策略不能当成本机增量。专属屏幕、电源、DTB、存储、BDS 和热阈值拒绝导入。详细处置见 [对照表](k90-reference-diff.md) 和版本锁。
