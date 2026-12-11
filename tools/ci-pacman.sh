#!/usr/bin/env bash
# CI only: enable multilib and the Hefftor repos in an archlinux container.
set -euo pipefail
if ! grep -q '^\[multilib\]' /etc/pacman.conf; then
    printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' >> /etc/pacman.conf
fi
cat >> /etc/pacman.conf <<'CONF'

[hefftor-repo]
SigLevel = Optional TrustAll
Server = https://repo.hefftorlinux.com/$repo/$arch

[hefftor-apps-repo]
SigLevel = Optional TrustAll
Server = https://repo.hefftorlinux.com/$repo/$arch

[hefftor-3p-repo]
SigLevel = Optional TrustAll
Server = https://repo.hefftorlinux.com/$repo/$arch
CONF
pacman -Syu --noconfirm --needed python python-yaml >/dev/null
