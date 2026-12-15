#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
#
# HefftorLinux packagecheck job.
#
# Runs first in the exec phase, before partitioning. It looks at the
# packages the chooser pages queued in globalstorage "packageOperations"
# and at whether the package mirrors can be reached right now.
#
# An entirely bundled selection needs no network or upgrade.
# For extra packages let pacman try all mirrors and resolve the upgrade
# with the selected packages before any partition changes.
import subprocess

import libcalamares


def pretty_name():
    return "Checking the packages you picked"


def mirrors_reachable():
    try:
        sync = subprocess.run(["pacman", "-Sy", "--noconfirm"], capture_output=True,
                              text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return False, "pacman -Sy timed out"
    if sync.returncode != 0:
        return False, sync.stderr.strip()[-500:] or "pacman -Sy failed"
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
    have = installed_packages()
    online, detail = (False, "")
    if set(wanted) - have:
        online, detail = mirrors_reachable()
    gs.insert("hasInternet", online)
    if online:
        targets = sorted({name_of(e) for op in operations for e in op.get("install", [])})
        try:
            result = subprocess.run(["pacman", "-Sup", "--needed", "--noconfirm",
                                     "--", *targets], capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            return ("Package check timed out", "No partitions have been changed.")
        if result.returncode:
            return ("Package selection cannot be installed",
                    "No partitions have been changed. " + result.stderr.strip()[-800:])
        return None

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
        return ("Package servers unavailable",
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
