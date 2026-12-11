#!/usr/bin/env python3
"""Print the package sets the installer can install, one set per line:
<label><TAB><space separated packages>
Each packagechooser item and each netinstall group (with its subgroups)
is one set, so conflicting alternatives are never resolved together."""
import glob
import os
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seen = set()


def names(pkgs):
    for p in pkgs or []:
        yield p["name"] if isinstance(p, dict) else p


def group_pkgs(g):
    out = list(names(g.get("packages")))
    for s in g.get("subgroups", []) or []:
        out += group_pkgs(s)
    return out


for p in sorted(glob.glob(f"{ROOT}/calamares-*/modules/packagechooser-*.conf")):
    for it in yaml.safe_load(open(p)).get("items", []):
        if it.get("packages"):
            line = f"{os.path.basename(p)}:{it['id']}\t{' '.join(it['packages'])}"
            if line not in seen:
                seen.add(line)
                print(line)
for p in sorted(glob.glob(f"{ROOT}/calamares-*/modules/netinstall-*.yaml")):
    for g in yaml.safe_load(open(p)):
        pk = [x for x in group_pkgs(g) if "LOCALE" not in x]
        line = f"{os.path.basename(p)}:{g['name']}\t{' '.join(pk)}"
        if line not in seen:
            seen.add(line)
            print(line)
