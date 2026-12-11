#!/bin/sh
# Usage: fix-vconsole.sh TARGET_ROOT
# Calamares writes the X11 layout name as the console KEYMAP when its
# kbd-model-map has no match (for example "au"), and Arch has no console
# keymap of that name, so systemd-vconsole-setup fails. Fall back to "us"
# for any KEYMAP that kbd doesn't ship, and set a console FONT so the
# mkinitcpio consolefont hook has one.
root="${1:?target root}"
conf="$root/etc/vconsole.conf"
kbd="$root/usr/share/kbd"
touch "$conf"

keymap=$(sed -n 's/^KEYMAP=//p' "$conf" | tr -d '"' | tail -n 1)
if [ -n "$keymap" ] && [ -z "$(find "$kbd/keymaps" -name "$keymap.map*" -print -quit 2>/dev/null)" ]; then
    echo "console keymap '$keymap' not found, using us"
    keymap=""
fi
[ -n "$keymap" ] || keymap=us
sed -i '/^KEYMAP=/d' "$conf"
echo "KEYMAP=$keymap" >> "$conf"

if ! grep -q '^FONT=' "$conf"; then
    for f in ter-v16n default8x16 lat2-16; do
        if [ -n "$(find "$kbd/consolefonts" -name "$f.*" -print -quit 2>/dev/null)" ]; then
            echo "FONT=$f" >> "$conf"
            break
        fi
    done
fi
echo "vconsole.conf:"; cat "$conf"
exit 0
