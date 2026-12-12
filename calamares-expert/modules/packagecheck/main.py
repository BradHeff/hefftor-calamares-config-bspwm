#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
#
# HefftorLinux packagecheck job.
#
# Runs first in the exec phase, before partitioning. It looks at the
# packages the chooser pages queued in globalstorage "packageOperations"
# and at whether the package mirrors can be reached right now.
#
# - Online: nothing changes; packages@choice syncs and installs as usual.
# - Offline: the live ISO ships no pacman sync databases, so any
#   "pacman -S" in the target fails. Packages that are already installed
#   on the live system (for example linux-zen and linux-zen-headers) are
#   taken off the list, so an offline install still works. If something
#   is left that would have to be downloaded, the install stops here with
#   a clear "no internet" message, before the disk is changed.

import shutil
import subprocess

import libcalamares

ARCH_MIRRORLIST = "/etc/pacman.d/mirrorlist"


def pretty_name():
    return "Checking the packages you picked"


def first_server(path):
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("Server") and "=" in line:
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return None


def mirrors_reachable():
    """Return (ok, detail). Quick curl probe, then a real pacman -Sy."""
    server = first_server(ARCH_MIRRORLIST)
    if server and shutil.which("curl"):
        url = server.replace("$repo", "core").replace("$arch", "x86_64") + "/core.db"
        probe = subprocess.run(["curl", "-fsS", "-o", "/dev/null", "--max-time", "15", url],
                               capture_output=True, text=True)
        if probe.returncode != 0:
            return False, (probe.stderr.strip() or "could not download " + url)
    try:
        sync = subprocess.run(["pacman", "-Sy", "--noconfirm"], capture_output=True,
                              text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return False, "pacman -Sy timed out"
    if sync.returncode != 0:
        err = [l for l in (sync.stderr or "").splitlines() if l.strip()]
        return False, err[-1] if err else "pacman -Sy failed"
    return True, ""


def installed_packages():
    out = subprocess.run(["pacman", "-Qq"], capture_output=True, text=True)
    return set(out.stdout.split())


def name_of(entry):
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict):
        return entry.get("package")
    return None


def run():
    gs = libcalamares.globalstorage
    operations = gs.value("packageOperations") if gs.contains("packageOperations") else []
    operations = list(operations or [])

    wanted = []
    for op in operations:
        for key in ("install", "try_install"):
            for entry in op.get(key, []) or []:
                name = name_of(entry)
                if name:
                    wanted.append(name)
    if not wanted:
        return None

    online, detail = mirrors_reachable()
    gs.insert("hasInternet", online)
    if online:
        libcalamares.utils.debug("packagecheck: mirrors reachable, leaving package list alone")
        return None

    libcalamares.utils.warning("packagecheck: no package mirrors ({}), installing offline".format(detail))
    have = installed_packages()

    missing = []
    trimmed = []
    for op in operations:
        new_op = {}
        for key, value in op.items():
            if key == "install":
                keep = [e for e in value if name_of(e) not in have]
                missing += [name_of(e) for e in keep]
                if keep:
                    new_op[key] = keep
            elif key == "try_install":
                skipped = [name_of(e) for e in value if name_of(e) not in have]
                if skipped:
                    libcalamares.utils.warning(
                        "packagecheck: offline, skipping optional packages " + " ".join(skipped))
            else:
                new_op[key] = value
        if any(k in new_op for k in ("install", "try_install", "remove", "try_remove", "localInstall")):
            trimmed.append(new_op)

    if missing:
        # The failure dialog shows this as plain text, so no HTML here.
        return ("No internet connection",
                "These packages are not on the live USB and have to be downloaded: {}.\n\n"
                "The installer could not reach the package servers ({}). "
                "Nothing on your disk has been changed.\n\n"
                "Connect to the internet and start the installer again, or pick options that "
                "are already on the live USB: the Linux Zen kernel and the Open source drivers "
                "graphics option."
                .format(", ".join(sorted(set(missing))), detail))

    libcalamares.utils.debug("packagecheck: everything picked is on the live system already")
    gs.insert("packageOperations", trimmed)
    return None
