# platina-droidspaces-kernel

为小米 8 青春版 (Mi 8 Lite / `platina`, SDM660) 编译一个启用 Droidspaces 所需全部内核选项的自定义内核。

## 背景

Stock 内核 (4.4.78) 缺少 `CONFIG_PID_NS` / `UTS_NS` / `IPC_NS` / `USER_NS` 等关键 namespace 与 cgroup 选项，导致 Droidspaces 的「需求检查」无法通过。现成第三方内核（如 Platinum Kernel 4.4.302 + KernelSU）同样缺 `PID_NS`。

本仓库用 GitHub Actions 云端编译，无需本地工具链：

- 上游源码：`NopeNopeGuy/kernel_xiaomi_sdm660`（`thirteen` 分支，含 KernelSU 子模块，明确支持 platina）
- 配置片段：`droidspaces.config`（来自 Droidspaces 官方 Non-GKI 要求清单）
- 内核补丁：`patches/`（Droidspaces 官方 Non-GKI 补丁 2 个，构建时 best-effort 尝试，失败自动跳过——这两个补丁针对新版内核布局，4.4 老内核多半用不上）
- 产物：AnyKernel3 卡刷包 + SHA256

> 核心其实只有配置：把 53 个 namespace/cgroup/网络选项加进 defconfig。补丁是可选项。

## 使用方法

1. `git push` 任意 commit 到 `main`，或在 Actions 页手动点 **Run workflow**。
2. 编译完成后，从 Actions 的 Artifacts 或 Releases 下载 `AnyKernel3-platina-droidspaces.zip`。
3. **刷入前务必先备份当前 boot 分区**：
   ```
   adb shell su -c 'dd if=/dev/block/bootdevice/by-name/boot of=/sdcard/boot-backup.img'
   adb pull /sdcard/boot-backup.img .
   ```
4. 在 recovery（TWRP 等）中卡刷该 zip，重启。
5. 手机端安装 Droidspaces APK，打开后到 **Settings → Requirements → Check Requirements**，确认 `[MUST HAVE]` 项全绿。
6. 全部通过后在 Containers 里选 Debian 发行版安装。

## 回滚

boot 分区坏了就从 fastboot 刷回备份：
```
fastboot flash boot boot-backup.img
```

## 已知风险

- 本机型无人在 Droidspaces 社区验证过，属于首次移植；出问题需自行排查。
- KernelSU + Magisk 22.1 需要按 Droidspaces 文档开启「守护进程模式」并重启。
- 若开机卡第一屏，多半是补丁与特定内核版本冲突，回滚 boot 即可。
