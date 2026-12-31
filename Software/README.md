# RK3566 软件与调试环境

本目录保存 OmniRouter 自研板已经上板验证的 Rockchip SDK 定制源码、配置和复现脚本。
配套硬件位于仓库根目录的 Hardware。构建基线为泰山派 RK3566 Linux 4.19.232 SDK。
完整 SDK 及工具链从原有 SDK 安装包准备，sdk-manifest.json 记录各子仓库基准提交。

## 当前配置

| 功能 | 配置 |
| --- | --- |
| 日志串口 | UART4_M0，GPIO1_A4 为 RX，GPIO1_A6 为 TX，1500000 / 8N1 |
| DDR | DMC 动态调频关闭，Loader 目标和 SCMI DDR 读数为 1056 MHz |
| USB | OTG / ADB 可用，两个 OHCI 控制器关闭 |
| 启动 | blank-misc.img，正常启动 |
| RTL8125BG-CG | Realtek r8125 9.016.01 内建驱动，PCIe Gen1 x1 |
| RTL8367RB-VB-CG | Linux v6.1 驱动移植到 4.19，GPIO SMI 管理，五个独立 DSA LAN 接口 |
| I/O 电压 | VCCIO6 按硬件修改后的 3.3 V 配置 |

## 换电脑使用

推荐 Ubuntu 22.04 或 WSL2 Ubuntu 22.04，将完整 SDK 解压到 Linux 文件系统。
准备至少 100 GB 可用空间。首次构建需要下载依赖，耗时取决于电脑和网络。

```sh
git clone https://github.com/Hanmori/OmniRouter.git
cd OmniRouter
python3 Software/scripts/apply-sdk.py ~/rk3566 --check
python3 Software/scripts/apply-sdk.py ~/rk3566
bash Software/scripts/build-sdk.sh ~/rk3566
```

首次使用私有仓库需要对应的 GitHub 访问权限。编译依赖见 [编译说明](docs/build.md)。
apply-sdk.py 会逐文件核验基准内容和覆盖文件，冲突时列出文件并停止。
首次应用前自动备份原文件到 SDK 的 .omnirouter/backups 目录，相同版本可重复应用。

build-sdk.sh 使用当前自研板的电源域配置，并处理此前遇到的 Buildroot 初始化、
OpenSSL 并行构建和旧版 SquashFS GCC 兼容问题，同时更新两套启动分区。
VCCIO6 的硬件电源必须已经是 3.3 V。

构建结果位于 SDK 的 rockdev，完整升级文件为 update.img。
整包升级会覆盖对应分区，写入前备份需要保留的数据。

## 目录

- sdk-overlay 保存可阅读、可编辑的源码，目录结构与 SDK 一致。
- sdk-manifest.json 记录基准提交、文件校验值和 Linux 权限。
- scripts/apply-sdk.py 将源码应用到配套 SDK。
- scripts/build-sdk.sh 完成配置、构建和打包。
- docs/build.md 记录依赖、增量编译及烧录方法。
- docs/bringup.md 记录串口、ADB、网口和当前限制。
- docs/testing.md 记录测试命令和已有性能基线。
- artifacts/SHA256SUMS 记录本次同步时的镜像校验值。

生成的镜像和 Buildroot 输出保存在 SDK 工作目录中。
本仓库保存构建这些镜像的定制源码，需要配套原始 SDK 安装包。
sdk-overlay 是交付副本。直接修改 SDK 后，应同时更新对应副本和校验清单，再提交到 Git。

## 验证记录

应用脚本已在临时原始文件环境中验证首次应用、冲突处理、权限保留和重复应用。
构建脚本已在当前完整 SDK 环境执行成功，完成 allsave 和 update.img 打包。
这次复现使用已有 Buildroot 下载缓存和构建输出，新电脑首次全量构建仍需验证。
上板验证范围和未完成的网线测试见 [板级调试记录](docs/bringup.md)。
