#!/usr/bin/env bash
# CI only: enable multilib and the Hefftor repos in an archlinux container.
set -euo pipefail
pacman-key --init
pacman-key --add "$(dirname "$0")/hefftor.asc"
pacman-key --lsign-key 35ABD7EADC13A3630E01D79D39B743A37E642A43
if ! grep -q '^\[multilib\]' /etc/pacman.conf; then
    printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
fi
cat >> /etc/pacman.conf <<'CONF'

[hefftor-repo]
SigLevel = Required TrustedOnly
Server = https://repo.hefftorlinux.com/signed/$repo/$arch

[hefftor-apps-repo]
SigLevel = Required TrustedOnly
Server = https://repo.hefftorlinux.com/signed/$repo/$arch

[hefftor-3p-repo]
SigLevel = Required TrustedOnly
Server = https://repo.hefftorlinux.com/signed/$repo/$arch
CONF
pacman -Syu --noconfirm --needed python python-yaml >/dev/null
