#!/usr/bin/env bash
set -euo pipefail

software_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
sdk_dir=$(realpath -- "${1:?Usage: bash build-sdk.sh /path/to/rk3566-sdk}")

python3 "$software_dir/scripts/apply-sdk.py" "$sdk_dir"
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
cd "$sdk_dir"
./build.sh device/rockchip/rk356x/BoardConfig-rk3566-tspi-v10.mk

io_check="$sdk_dir/kernel/arch/arm64/boot/dts/rockchip/.tspi-rk3566-user-v10-linux.dtb.dts.tmp.domain"
cat > "$io_check" <<'VOLTAGES'
PMUIO2 Supply Power Voltage1:3300000
VCCIO1 Supply Power Voltage1:3300000
VCCIO3 Supply Power Voltage1:3300000
VCCIO4 Supply Power Voltage1:1800000
VCCIO5 Supply Power Voltage1:3300000
VCCIO6 Supply Power Voltage1:3300000
VCCIO7 Supply Power Voltage1:3300000
VOLTAGES

for config in rockchip_rk3566 rockchip_rk356x_recovery; do
    output="$sdk_dir/buildroot/output/$config"
    make -C buildroot O="$output" "${config}_defconfig"
    if grep -q '^BR2_PACKAGE_LIBOPENSSL=y' "$output/.config"; then
        make -C "$output" BR2_JLEVEL=1 PARALLEL_JOBS=1 libopenssl
    fi
    make -C "$output" host-squashfs-dirclean
    make -C "$output" HOSTCC="/usr/bin/gcc -fcommon" host-squashfs
    make -C "$output" eudev-reinstall rkscript-rebuild
done

./build.sh allsave
sha256sum rockdev/boot.img rockdev/recovery.img rockdev/update.img
