# 板级调试记录

## 串口和启动

| 信号 | RK3566 引脚 |
| --- | --- |
| UART4_RX_M0 | GPIO1_A4 |
| UART4_TX_M0 | GPIO1_A6 |

串口设置为 1500000、8N1、无流控，USB 转 TTL 的 RX 接板上 TX，TX 接板上 RX，接公共地。
电平与对应 I/O 域匹配，模块 VCC 留空。

U-Boot、SPL、DDR 参数和 Linux 日志已按 UART4_M0 配置。
ATF 使用原 SDK 二进制，独立 ATF 日志路径未单独修改。
Linux 使用 ttyFIQ0，保留 initcall_debug、loglevel=8 和 ignore_loglevel。
系统通过 ADB 连接，misc 选择 blank-misc.img。

## 已处理的启动故障

1. OHCI0 初始化时出现 RCU Stall，禁用后同样现象出现在 OHCI1。
2. 当前关闭 fd840000 和 fd8c0000 两个 OHCI 节点，保留 EHCI 和 USB OTG。
3. 普通系统运行 modetest 附近出现 DDR 变频异常和内核 Oops。
4. 禁用 DMC 动态调频后可以正常启动。

DDR 初始化日志曾在 528 MHz、780 MHz 频点显示写训练失败。
当前固定配置通过启动和短时带宽负载，全频点稳定性需要继续验证。
SCMI DDR 读数为 1056 MHz，DPLL / DDR1X 读数为 528 MHz。
颗粒标称 4266 MT/s，板上外部 CK 和传输速率的换算尚待进一步确认。

## 网口

| Linux 接口 | 硬件 |
| --- | --- |
| enp1s0 | PCIe RTL8125BG-CG |
| eth0 | RK3566 GMAC1 与 RTL8367 的 RGMII CPU 上联 |
| lan1 | RTL8367 port 0，J5 |
| lan2 | RTL8367 port 1，J6 |
| lan3 | RTL8367 port 2，J7 |
| lan4 | RTL8367 port 3，J8 |
| lan5 | RTL8367 port 4，J9 |

RTL8125 使用 Realtek r8125 9.016.01 内建驱动，PCI ID 为 10ec:8125。
PCIe 暂设 Gen1 x1，目标 2.5GbE 吞吐测试前需要验证 Gen2 x1。
当前设备没有烧写有效的 RTL8125 永久 MAC，驱动会分配随机本地 MAC。

RTL8367 通过 GPIO SMI 识别为 RTL8367RB-VB。
GPIO4_B6 为时钟，GPIO4_B7 为数据。
五个内部 PHY 均读到 0x001cc942，DSA 端口注册成功。
SMI 驱动在 late init 注册，匹配当前 I/O 域初始化顺序。
交换机中断脚未连接，PHY 状态使用轮询。

GMAC1 使用 RGMII M1，连接 EXT1 / CPU port 6，固定 1000 Mb/s 全双工。
SoC TX/RX 延时为 0，交换机 TX 延时 2000 ps、RX 延时 1800 ps。
CPU 上联的固定链路状态可显示 UP，实际收发和延时裕量需要接线测试。
本次调试没有网线，五个外部端口的协商和吞吐尚未验证。

五个 LAN 接口当前独立，没有自动配置 br-lan、LAN IP、DHCP 或 VLAN。
此移植版本没有交换机硬件桥接或 VLAN 卸载。

```sh
ip link
lspci -nnk
ethtool enp1s0
ethtool lan1
ethtool -S lan1
dmesg | grep -Ei 'rtl836|realtek-smi|DSA:|vccio6|Link is Up'
```

接入 J5 后，根据对端网络给 lan1 配置测试地址，再测试 ping 和 iperf3。

## 电源域

VCCIO6 硬件已经修改为 3.3 V，vccio6-supply 指向 vcc_3v3。
此设置对应当前实板，新版硬件应重新核对供电。

## 后续验证

- 五个端口的 10/100/1000 Mb/s 协商和双向收发。
- RGMII 延时扫描、持续流量下的 FCS 和丢包计数。
- 多次冷启动、DDR 长时间校验和 eMMC 持续读写。
- RTL8125 PCIe Gen2 配置及 2.5GbE 吞吐。
- 按产品需求配置 LAN 桥接、WAN、VLAN 和固定 MAC。
