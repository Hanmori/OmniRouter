# DDR、eMMC 与网口测试

## DDR

运行前确认 MemAvailable，给系统保留约 400 至 500 MiB。

```sh
free -m
memtester 512M 3
memtester 1024M 10
stress-ng --cpu 4 --vm 1 --vm-bytes 512M --vm-keep --verify --timeout 1h --metrics-brief
stress-ng --stream 1 --timeout 60s --metrics-brief
stress-ng --stream 4 --timeout 60s --metrics-brief
grep -Ei 'scmi_ddr|dpll|ddr1x' /sys/kernel/debug/clk/clk_summary
```

记录的 STREAM 单进程为 3786.60 MB/s，四进程合计为 4567.14 MB/s。
这些数值用于相同条件下比较，频率还需结合时钟和 PHY 配置确认。
DMC 关闭后，/sys/class/devfreq/dmc/cur_freq 不会注册。

## eMMC

先确认 /userdata 已挂载到 eMMC，并有足够空间。
测试使用普通文件，写入会消耗介质寿命。

```sh
df -h /userdata
cat /proc/mounts | grep ' /userdata '
mkdir -p /userdata/storage-test
fio --name=seqwrite --filename=/userdata/storage-test/fio-test.bin \
  --size=512M --rw=write --bs=1M --ioengine=sync --iodepth=1 \
  --direct=1 --end_fsync=1 --group_reporting
fio --name=seqread --filename=/userdata/storage-test/fio-test.bin \
  --size=512M --rw=read --bs=1M --ioengine=sync --iodepth=1 \
  --direct=1 --group_reporting
fio --name=randread --filename=/userdata/storage-test/fio-test.bin \
  --size=512M --rw=randread --bs=4k --ioengine=sync --iodepth=1 \
  --direct=1 --runtime=60 --time_based --group_reporting
fio --name=verify --filename=/userdata/storage-test/verify.bin \
  --size=256M --rw=write --bs=128k --ioengine=sync --direct=1 \
  --verify=crc32c --do_verify=1 --verify_fatal=1 --end_fsync=1 --group_reporting
```

| 已记录项目 | 结果 |
| --- | --- |
| 模式 | HS200，8 bit，198 MHz，1.8 V I/O |
| 1 MiB 顺序写 | 64.6 MB/s |
| 1 MiB 顺序读 | 136 MB/s |
| 4 KiB QD1 随机读 | 1490 IOPS，约 6.1 MB/s |
| 256 MiB CRC32C 回读 | err=0 |

这是短时性能与校验基线，长期可靠性及掉电一致性仍需验证。

## 网口

接线后先用 ethtool 确认协商，再给两端配置同一测试网段的地址。
板上提供 iperf3，对端安装兼容版本。

```sh
ethtool lan1
ethtool -S lan1
iperf3 -s
```

对端将板子地址替换为实际测试地址。

```sh
iperf3 -c <板子IP> -t 60
iperf3 -c <板子IP> -t 60 -R
```

五个千兆口到 CPU 的流量共享一条 1 Gb/s RGMII 上联。
当前 DSA 移植通过 CPU 处理桥接流量，未实现硬件交换卸载。
压测时保留串口或 dmesg 日志，观察超时、FCS、丢包和内核异常。
