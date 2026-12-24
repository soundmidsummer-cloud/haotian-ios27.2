# upstream-sync-report

2026-12-24T13:04:21+00:00

https://github.com/oosexgang/hakios-xnu-kernel.git

f6255b626910bede2f147b91f763af359119fd9f..af2c28996adea7dabcc63fe323a8170e1e8b9dd3

5 commits

~~~text
af2c28996adea7dabcc63fe323a8170e1e8b9dd3 Merge pull request #72 from advnpzn/boards/external-packages
e6bc7ddbd060034c4f5cd3bca089a9dca091edcf boards: honor HAKIOS_DEVICES when importing the package reader
e0a081abc507a8856b09576efbfb901dfc7497de drivers/iokit/BoardGPU: add pre-allocated spare buffers, hang blame, and 4 GiB max limit
2d101f8c6bcd4b9871ed94508b1642f27fb90720 graphics/arcturus/runtime: add CAMetalLayer drawable unstick and client app gating
ca471628dff4fc8f9cf958e7e568020bd61d58b6 mescal library: Weather's signature from sapd too
M	components/apple-id/src/inject_mescal.m
M	drivers/iokit/BoardGPU.cpp
M	graphics/arcturus/runtime/ArcturusEngineCA.m
M	tools/boards.py
M	workbench/boards_test.py
M	workbench/mkboot_test.py
~~~

Already present e6bc7ddbd060034c4f5cd3bca089a9dca091edcf

Conflict at patches/kernel-0041-adreno-gen8-hwsched-preempt.patch
error: patch failed: drivers/iokit/BoardGPU.cpp:1868
error: drivers/iokit/BoardGPU.cpp: patch does not apply


Trial only. The device checkout and production lock were left intact.
