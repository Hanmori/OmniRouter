# 第三方源码

源码原有版权和许可证声明随文件保留，许可适用于对应软件源码。
硬件工程的许可由其原有声明决定。

| 组件 | 版本和来源 |
| --- | --- |
| r8125 | Realtek 9.016.01，Debian 保存的原始发布包 |
| rtl8365mb / Realtek SMI | Linux v6.1，适配 Linux 4.19 DSA |
| RTL8_4 标签格式 | Linux v6.1 net/dsa/tag_rtl8_4.c，适配 Linux 4.19 |

r8125 原始包地址如下。
https://deb.debian.org/debian/pool/non-free/r/r8125/r8125_9.016.01.orig.tar.bz2

原始包 SHA-256 为

```text
5434b26500538a62541c55cd09eea099177f59bd9cc48d16969089a9bcdbbd41
```

Realtek 官方下载页如下。
https://www.realtek.com/Download/List?cate_id=584

Linux 上游源码地址如下。
https://github.com/torvalds/linux/tree/v6.1/drivers/net/dsa/realtek
https://github.com/torvalds/linux/blob/v6.1/net/dsa/tag_rtl8_4.c

SDK 中的 DDR、SPL、ATF 和交叉编译器使用原 SDK 二进制。
UART4 DDR 文件在本地构建时从原文件生成。
本目录保存对应的源码和构建配置，二进制授权以原 SDK 为准。
