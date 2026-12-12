#!/usr/bin/env python3
"""Static checks for the HefftorLinux Calamares config.

- every .conf/.yaml/.desc file parses as YAML
- every instance used in settings.conf is defined and its config exists
- netinstall groupsUrl files exist in the same mode's modules folder
- packagechooser screenshots exist in the branding folder
- basic and expert ship identical branding
Run from the repository root:  python3 tools/validate.py
To check a config made by tools/make-edition.py, pass the folder it wrote:
  python3 tools/validate.py /tmp/xfce
"""
import filecmp
import glob
import os
import sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODES = ["calamares-basic", "calamares-expert"]
errors = []


def load(path):
    try:
        with open(path) as f:
            return yaml.safe_load(f)
    except Exception as e:  # noqa: BLE001
        errors.append(f"{path}: YAML error: {e}")
        return None


for mode in MODES:
    base = os.path.join(ROOT, mode)
    for p in glob.glob(f"{base}/**/*.conf", recursive=True) + glob.glob(f"{base}/**/*.yaml", recursive=True) \
            + glob.glob(f"{base}/**/*.desc", recursive=True):
        load(p)

    settings = load(os.path.join(base, "settings.conf")) or {}
    inst = {f"{i['module']}@{i['id']}": i for i in settings.get("instances", [])}
    for i in inst.values():
        if "config" in i and not os.path.exists(os.path.join(base, "modules", i["config"])):
            errors.append(f"{mode}: instance {i['module']}@{i['id']} config {i['config']} missing")
    for phase in settings.get("sequence", []):
        for key in list(phase.values())[0]:
            if "@" in key and key not in inst:
                errors.append(f"{mode}: sequence uses undefined instance {key}")

    brand = os.path.join(base, "branding", settings.get("branding", ""))
    desc = load(os.path.join(brand, "branding.desc")) or {}
    for k, v in (desc.get("images") or {}).items():
        if not os.path.exists(os.path.join(brand, v)):
            errors.append(f"{mode}: branding image {k}={v} missing")
    for k in ("slideshow",):
        if desc.get(k) and not os.path.exists(os.path.join(brand, desc[k])):
            errors.append(f"{mode}: branding {k} {desc[k]} missing")
    if desc.get("sidebar", "").startswith("qml") and not os.path.exists(os.path.join(brand, "calamares-sidebar.qml")):
        errors.append(f"{mode}: sidebar qml but calamares-sidebar.qml missing")

    for p in glob.glob(f"{base}/modules/netinstall-*.conf"):
        c = load(p) or {}
        urls = c.get("groupsUrl")
        urls = urls if isinstance(urls, list) else [urls]
        for u in urls:
            if isinstance(u, str) and u.startswith("file://"):
                want = f"/etc/{mode}/modules/"
                path = u[len("file://"):]
                if not path.startswith(want):
                    errors.append(f"{p}: groupsUrl {u} is not under {want}")
                elif not os.path.exists(os.path.join(base, "modules", os.path.basename(path))):
                    errors.append(f"{p}: groupsUrl target {os.path.basename(path)} missing")

    for p in glob.glob(f"{base}/modules/packagechooser-*.conf"):
        c = load(p) or {}
        ids = set()
        for it in c.get("items", []):
            if it.get("id") in ids:
                errors.append(f"{p}: duplicate id {it.get('id')}")
            ids.add(it.get("id"))
            shot = it.get("screenshot")
            if shot and not shot.startswith(":/") and not os.path.exists(os.path.join(brand, shot)):
                errors.append(f"{p}: screenshot {shot} missing in branding")
            if c.get("method") == "packages" and it.get("id") and not it.get("packages"):
                errors.append(f"{p}: item {it.get('id')} has no packages")
        if c.get("default") and c["default"] not in ids:
            errors.append(f"{p}: default {c['default']} is not an item id")

cmp = filecmp.dircmp(*(os.path.join(ROOT, m, "branding") for m in MODES))


def walk(d, prefix=""):
    for n in d.left_only + d.right_only + d.diff_files:
        errors.append(f"branding differs between basic and expert: {prefix}{n}")
    for n, sub in d.subdirs.items():
        walk(sub, prefix + n + "/")


walk(cmp)

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("config OK")
