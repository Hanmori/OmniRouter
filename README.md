# OmniRouter

OmniRouter 是一个基于 **Rockchip RK3566** 的自研软路由与交换机一体化项目，集成 **1 个 2.5G 网口和 5 个千兆网口**。项目希望在一块主板上实现 Linux 软路由功能与多端口以太网交换，逐步完成硬件设计、驱动适配、网络配置和性能验证。

**目前项目处于软硬件联调阶段。** 本 README 为初版项目介绍，功能、性能和使用方法将随调试进展持续更新。

## 项目目标

- 完成 RK3566 自研主板的启动、存储和网络驱动适配。
- 基于 Linux 实现路由、NAT、防火墙及 WAN/LAN 配置。
- 调通五个千兆交换机端口，逐步完善桥接、VLAN 和端口管理。
- 验证 2.5G 网口、交换机数据通路及整机长期稳定性。
- 整理可复现的构建与调试资料，方便在不同电脑上继续开发。

## 硬件方案

| 模块 | 方案 |
| --- | --- |
| 主控 | Rockchip RK3566，四核 Cortex-A55 |
| 内存 | 2 GB LPDDR4/LPDDR4X，CXDB4CBAM-ML-A |
| 存储 | 8 GB eMMC，XT28EG08GA1SLECGA |
| 2.5G 以太网 | Realtek RTL8125BG-CG，通过 PCIe 连接 |
| 千兆交换机 | Realtek RTL8367RB-VB-CG，提供五个外部千兆端口 |
| 交换机 CPU 上联 | RK3566 GMAC1，通过 RGMII 连接，配置为 1 Gbps 全双工 |
| 电源管理 | RK809-5 |
| 调试接口 | UART4_M0 串口、USB OTG / ADB |

网络连接关系如下。

```text
                         ┌────────────────────┐
                         │       RK3566       │
                         │     Linux 系统     │
                         └─────┬────────┬─────┘
                               │        │
                            PCIe      RGMII
                               │        │
                       ┌───────┴──┐  ┌──┴───────────┐
                       │ RTL8125  │  │ RTL8367RB-VB │
                       └────┬─────┘  └──────┬───────┘
                            │               │
                       1 × 2.5G        5 × 千兆网口
```

WAN/LAN 的角色划分将由后续软件配置确定。五个千兆口与 CPU 之间共享一条 1 Gbps RGMII 上联，端口间硬件交换及卸载能力需要进一步适配和验证。

## 当前进度

| 项目 | 状态 |
| --- | --- |
| 主板启动 | 已进入 Linux / Buildroot 系统 |
| 串口与 ADB | 已可用于调试，串口为 UART4_M0、1500000 / 8N1 |
| eMMC | 已完成短时顺序读写、随机读及数据校验测试 |
| DDR | 已完成短时带宽测试，长期稳定性和初始化参数仍在验证 |
| RTL8125 | PCIe 已枚举，r8125 驱动已绑定，网线收发与吞吐待验证 |
| RTL8367 | 已识别芯片并注册 lan1～lan5，管理接口和 PHY 查询正常 |
| 交换机外部链路 | 网线协商、实际收发及 RGMII 时序裕量待验证 |
| 路由与交换配置 | WAN/LAN、桥接、DHCP、NAT、防火墙及 VLAN 待完善 |

当前固件使用 Linux 4.19.232 和 Buildroot，基于泰山派 RK3566 SDK 进行板级适配。RTL8125 使用 Realtek r8125 9.016.01，RTL8367 使用移植到 4.19 的 DSA 驱动。

联调固件中关闭了 DDR 动态调频和两个 OHCI 控制器，PCIe 暂设 Gen1 x1。VCCIO6 已按实板修改为 3.3 V。上述配置及尚未完成的验证详见 [板级调试记录](Software/docs/bringup.md)。

## 仓库结构

```text
OmniRouter/
├── Hardware/          # 原理图与 PCB 工程
├── Manufacture/       # BOM、生产与加工资料
├── Software/          # SDK 定制源码、配置及构建脚本
│   ├── sdk-overlay/   # 与原 SDK 目录对应的定制源码
│   ├── scripts/       # 源码应用与构建脚本
│   ├── docs/          # 编译、板级调试和测试说明
│   └── third-party/   # 第三方源码来源与许可说明
└── README.md
```

## 开始开发

建议使用 Ubuntu 22.04 或 WSL2 Ubuntu 22.04，将配套的原始 RK3566 SDK 解压到 Linux 文件系统。

```sh
git clone https://github.com/Hanmori/OmniRouter.git
cd OmniRouter

python3 Software/scripts/apply-sdk.py ~/rk3566 --check
python3 Software/scripts/apply-sdk.py ~/rk3566
bash Software/scripts/build-sdk.sh ~/rk3566
```

将 `~/rk3566` 替换为实际 SDK 路径。仓库保存定制源码和配置，构建还需要配套原始 SDK 与其中的工具链，基准提交记录在 `Software/sdk-manifest.json`。

- [软件说明与环境准备](Software/README.md)
- [编译、增量构建与烧录](Software/docs/build.md)
- [串口、ADB 与网口调试](Software/docs/bringup.md)
- [DDR、eMMC 与网络测试](Software/docs/testing.md)
- [第三方源码与许可](Software/third-party/README.md)

## 后续计划

- 完成五个千兆口和 2.5G 网口的链路与双向吞吐测试。
- 完善 RTL8367 的端口管理、桥接与 VLAN 配置。
- 建立软路由 WAN/LAN、地址分配、NAT 和防火墙配置。
- 持续验证 DDR、eMMC、供电、散热及整机运行稳定性。
- 软硬件方案稳定后，更新正式 README、使用说明和测试结果。
