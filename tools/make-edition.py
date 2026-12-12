#!/usr/bin/env python3
"""Turn this (bspwm) installer config into another edition's config.

    python3 tools/make-edition.py EDITION DEST

Copies calamares-basic and calamares-expert into DEST (for example
$pkgdir/etc in a PKGBUILD), then applies editions/EDITION/edits.json:
  files  copy editions/EDITION/<src> over <path> in both modes
  edits  replace 'find' with 'replace' in a file of both modes; 'find' must
         appear exactly once, so a change to the bspwm config that moves the
         text makes this fail instead of quietly shipping bspwm settings
Only the Python standard library is used.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODES = ["calamares-basic", "calamares-expert"]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    edition, dest = sys.argv[1], sys.argv[2]
    edir = os.path.join(ROOT, "editions", edition)
    with open(os.path.join(edir, "edits.json")) as f:
        spec = json.load(f)
    errors = []
    os.makedirs(dest, exist_ok=True)
    for mode in MODES:
        out = os.path.join(dest, mode)
        if os.path.exists(out):
            shutil.rmtree(out)
        shutil.copytree(os.path.join(ROOT, mode), out, symlinks=True)
        for target, src in spec.get("files", {}).items():
            shutil.copyfile(os.path.join(edir, src), os.path.join(out, target))
        for e in spec.get("edits", []):
            path = os.path.join(out, e["file"])
            with open(path) as f:
                text = f.read()
            n = text.count(e["find"])
            if n != 1:
                errors.append(f"{mode}/{e['file']}: expected 1 match, found {n}: {e['find'][:60]!r}")
                continue
            with open(path, "w") as f:
                f.write(text.replace(e["find"], e["replace"]))
    if errors:
        sys.exit("make-edition failed:\n  " + "\n  ".join(errors))
    print(f"wrote the {edition} installer config to {dest}")


if __name__ == "__main__":
    main()
