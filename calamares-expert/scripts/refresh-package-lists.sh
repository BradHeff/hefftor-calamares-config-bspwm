#!/bin/sh
# Usage: refresh-package-lists.sh TARGET_ROOT
# Download pacman's package lists (sync databases) into the new system, so
# `pacman -Su` and `pacman -S` work on the first boot. archiso ships none,
# and Calamares only refreshes them when a choice needed the internet.
# Runs from the live system (its network and DNS); no upgrade is done.
# Offline it fails quietly and the install carries on.
root="${1:?target root}"
[ -f "$root/etc/pacman.conf" ] || exit 0
if timeout 100 pacman --noconfirm -Sy \
        --root "$root" --dbpath "$root/var/lib/pacman" \
        --config "$root/etc/pacman.conf" --gpgdir "$root/etc/pacman.d/gnupg" \
        --cachedir "$root/var/cache/pacman/pkg"; then
    echo "Package lists downloaded"
else
    echo "Package lists not downloaded (offline?); run 'sudo pacman -Syu' later"
fi
exit 0
