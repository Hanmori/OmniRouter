# 编译和烧录

## 环境

推荐 Ubuntu 22.04 x86_64，SDK 放在 Linux 文件系统，例如 ~/rk3566。
Windows 端准备 Git、ADB 和带瑞芯微 USB 驱动的 RKDevTool。

```sh
sudo apt-get update
sudo apt-get install build-essential gcc-9 g++-9 git make bc bison flex \
  bzip2 xz-utils unzip zip cpio rsync wget curl file perl python3 \
  pkg-config libssl-dev libncurses-dev device-tree-compiler whiptail \
  gawk patch gettext texinfo autoconf automake libtool
```

记录的工作环境使用 GCC 9 构建宿主程序。已有默认编译器能够兼容时可继续使用。
交叉编译器随原始 Rockchip SDK 提供。

## 完整构建

```sh
python3 Software/scripts/apply-sdk.py ~/rk3566 --check
python3 Software/scripts/apply-sdk.py ~/rk3566
bash Software/scripts/build-sdk.sh ~/rk3566
```

清单中的 base_sha256 对应原始 SDK 文件，sha256 对应 OmniRouter 版本。
脚本会先检查所有文件，再备份并写入。有局部修改时，先合并冲突后再运行。

构建脚本设置板型和电源域确认记录，初始化普通系统与 Recovery 的 Buildroot 输出，
以单线程预编译 OpenSSL，以 GCC -fcommon 构建旧版宿主 SquashFS，再运行 SDK allsave。

## 增量构建

完成一次完整构建后，修改内核或设备树可执行下面的命令。

```sh
cd ~/rk3566
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
./build.sh kernel recovery firmware updateimg
```

修改 external/rkscript/S50usbdevice 或 Buildroot 的 S10udev 后，重新安装两套系统的脚本。

```sh
for config in rockchip_rk3566 rockchip_rk356x_recovery; do
  make -C "buildroot/output/$config" eudev-reinstall rkscript-rebuild
done
./build.sh buildroot recovery firmware updateimg
```

Recovery 有独立的设备树和根文件系统镜像，调试时同步更新。

## 升级

板子进入系统后切换到 Loader。

```sh
adb reboot loader
```

RKDevTool 显示发现一个 LOADER 设备后，选择 rockdev/update.img 升级。
也可以通过板上按键进入 Maskrom 后升级。升级过程中保持供电和 USB 稳定。

当前分区布局为 uboot、misc、boot、recovery、backup、rootfs、oem、userdata。
以板上实际显示的 /dev/block/by-name 为准。

## 已遇到的构建问题

- 输出缺少 .config 或 Makefile 时，执行 build-sdk.sh 中的 defconfig 初始化命令。
- bzcat 缺失时安装 bzip2。
- OpenSSL 的 .d.tmp 文件报错时，使用 BR2_JLEVEL=1 PARALLEL_JOBS=1 单独构建 libopenssl。
- 宿主 SquashFS 重复定义报错时，清理该包后使用 HOSTCC="/usr/bin/gcc -fcommon" 构建。
- fakeroot 提示补丁重复应用时，清理对应输出目录里的 host-fakeroot 包后再构建。
- IO Domain Checklist 数值应与硬件供电一致，当前 VCCIO6 已改为 3.3 V。
