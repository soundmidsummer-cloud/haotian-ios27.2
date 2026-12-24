# OOSEX 逐项决策

每行 SHA 在 [文件差异](upstream-diff.md) 展开，适用基线为 common。A 必需、B 建议、C 适配、D 硬件排除、E 等效、F 冲突或待证。

|分类与来源|原始实现 → 修改|本机与依赖|ABI 和验证|
|---|---|---|---|
|A e6bc7ddb tools/boards.py|仅 CLI 合并 HAKIOS_DEVICES → 导入后也动态读取|旧包由 tools/device.py 复制，回移外部目录搜索，避免改写源码|仅 Python 搜索行为，隔离目录加载 haotian|
|B e6bc7ddb workbench/boards_test.py、mkboot_test.py|无外部包导入回归 → 两个增加测试|和上项同批，并在 Linux 执行|不改目标 ABI，验证优先级及 mkboot|
|F e0a081ab drivers/iokit/BoardGPU.cpp|单缓冲 256 MiB → 4 GiB 上限、备用池和重复挂起终止客户|0041 实测冲突，另涉及 0082/0086/0109、fence、内存预算|进程生命周期和分配语义改变，隔离，先测尺寸溢出、回收和 OOM|
|C 2d101f8c graphics/arcturus/runtime/ArcturusEngineCA.m|新增 CAMetalLayer 等待观测、解阻及应用筛选|当前使用 AnnibaleMetal/gpu2，不能混用 interpose|Objective-C 方法和 drawable 生命周期，切换后端前须独立验证|
|F ca471628 components/apple-id/src/inject_mescal.m|Weather 进程的 sapd 请求路径改变|用户态版本未证且不属于设备构建依赖，暂不纳入|私有接口，需独立的匹配系统环境|
|D / E 基线|redwood 板参数排除，通用构建与其余子系统差集为零|保留设备层，复用锁定源|无新增 ABI，运行旧队列和 host tests|

af2c2899 是合并提交，没有额外文件。锁定可构建的基线并回移 e6bc7ddb 的完整三文件 diff。另记录已观察到的远端头，不能将观察值写成已重放基线。
