#!/usr/bin/env bash
# Check that every package the installer can install exists and resolves.
# Runs on Arch (CI uses the archlinux container). Needs the Hefftor repos
# and multilib in /etc/pacman.conf; tools/ci-pacman.sh sets them up.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
fail=0
pacman -Sy >/dev/null
while IFS=$'\t' read -r label pkgs; do
    missing=()
    for p in $pkgs; do
        pacman -Si "$p" >/dev/null 2>&1 || missing+=("$p")
    done
    if ((${#missing[@]})); then
        echo "MISSING  $label: ${missing[*]}"
        fail=1
        continue
    fi
    # resolve dependencies without downloading anything
    if ! out=$(pacman -Sp --noconfirm --print-format '%n' $pkgs 2>&1 >/dev/null); then
        echo "UNRESOLVABLE  $label"
        echo "$out" | sed 's/^/    /'
        fail=1
    else
        echo "ok       $label"
    fi
done < <(python3 "$here/list-packages.py")
exit $fail
