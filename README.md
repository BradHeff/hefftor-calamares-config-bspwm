# Hefftor Calamares configuration


Requires Calamares 3.3 or newer (Qt6). The module configs use the 3.3 key
names: `user`/`hostname` maps in users.conf, `kernelSearchPath` in
bootloader.conf, list-style options and `efi: true` mounts in mount.conf, and
`defaultDesktopEnvironment` in displaymanager.conf. Microcode is loaded by the
mkinitcpio `microcode` hook, so the old custom `ucode` module is gone and
intel-ucode/amd-ucode are no longer removed after install.

## Look and feel

The `hefftorlinux` branding (identical in `calamares-basic` and
`calamares-expert`) uses the hefftorlinux.com dark palette and the logo's
red to blue gradient:

- `calamares-sidebar.qml`: progress sidebar with logo, numbered steps and
  ticks for finished steps (needs Calamares built with QML support)
- `stylesheet.qss`: dark theme for every page, accent `#8f96f2`
- `show.qml`: install slideshow (slideshowAPI 2)
- `welcome.png` and `chooser/*.png`: rendered by
  `tools/make-branding-images.py` (Pillow); edit the script and re-run it
  rather than editing the PNGs
- `fonts/`: Lato (SIL OFL 1.1), loaded by the QML files

Previews of the pages are in `docs/preview/`.

## What the user can choose

| Page | Basic | Expert | Module |
| --- | --- | --- | --- |
| Kernel: linux, lts, zen, hardened (with headers) | yes | yes | `packagechooser@kernel` |
| Graphics: open source (Mesa) or NVIDIA open DKMS | yes | yes | `packagechooser@gpu` |
| Extra browsers: Chromium, Vivaldi, Falkon, qutebrowser | | yes | `packagechooser@browser` |
| Office: LibreOffice Fresh or Still, AbiWord + Gnumeric | | yes | `packagechooser@office` |
| Software: grouped categories, single apps selectable | | yes | `netinstall@software` |

Everything is installed by `packages@choice` with `pacman --needed`, so
nothing already on the live image is downloaded twice. Every package must
exist in Arch (core, extra, multilib) or a Hefftor repo, because one
missing name aborts the install.

## Installing without internet

The live ISO has no pacman sync databases, so `pacman -S` in the new system
only works online. The `packagecheck` job (in `modules/packagecheck/`) runs
first in the exec phase, before the disk is partitioned:

- If the package mirrors answer, nothing changes.
- If they don't, packages that are already on the live system (Linux Zen and
  its headers, Mesa) are dropped from the list, so an offline install with
  those choices finishes.
- If anything picked still has to be downloaded, the install stops with a
  "No internet connection" message that names the packages. The disk has not
  been touched at that point.

## Checks

- `python3 tools/validate.py`: YAML parses, instances and files referenced
  by settings.conf, netinstall and packagechooser exist, branding matches
  in both modes
- `tools/check-packages.sh` (on Arch): every package set exists and
  resolves. CI runs both in `.github/workflows/check.yml`.

## Other editions (XFCE)

This repository is the single source for every edition's installer. The
bspwm config is the one in `calamares-basic` and `calamares-expert`; other
editions are made from it at package build time:

```bash
python3 tools/make-edition.py xfce "$pkgdir/etc"
```

`editions/xfce/edits.json` lists what changes for XFCE: the default session
(`startxfce4` / `xfce.desktop`), the config package removed after install,
the desktop slide in the slideshow and the Welcome image
(`editions/xfce/welcome.png`, made by `tools/make-branding-images.py`). Each
edit must match exactly once, so if a bspwm change moves the text the XFCE
package build fails instead of shipping bspwm settings. CI builds the XFCE
config and runs `tools/validate.py` on it too.

`editions/gnome/edits.json` does the same for GNOME, and also switches the
display manager from SDDM to GDM (`gnome-session` / `gnome.desktop`).

`editions/herbstluftwm/edits.json` changes the default session to
`herbstluftwm` and rewrites the desktop slide. Everything else (SDDM,
package choices, branding) is the same as bspwm.
