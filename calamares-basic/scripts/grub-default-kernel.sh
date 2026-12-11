#!/bin/sh
# Usage: grub-default-kernel.sh TARGET_ROOT
# If the Kernel page added linux, linux-lts or linux-hardened, set
# GRUB_TOP_LEVEL to it so it is the default boot entry. Otherwise (Linux
# Zen chosen) leave GRUB's ordering alone.
root="${1:?target root}"
cfg="$root/etc/default/grub"
[ -f "$cfg" ] || exit 0
for k in linux linux-lts linux-hardened; do
    if [ -e "$root/boot/vmlinuz-$k" ]; then
        sed -i '/^#\{0,1\}GRUB_TOP_LEVEL=/d' "$cfg"
        printf 'GRUB_TOP_LEVEL="/boot/vmlinuz-%s"\n' "$k" >> "$cfg"
        echo "GRUB default kernel: $k"
        exit 0
    fi
done
echo "GRUB default kernel: unchanged"
exit 0
