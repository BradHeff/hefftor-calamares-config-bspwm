# Hefftor Calamares configuration


Requires Calamares 3.3 or newer (Qt6). The module configs use the 3.3 key
names: `user`/`hostname` maps in users.conf, `kernelSearchPath` in
bootloader.conf, list-style options and `efi: true` mounts in mount.conf, and
`defaultDesktopEnvironment` in displaymanager.conf. Microcode is loaded by the
mkinitcpio `microcode` hook, so the old custom `ucode` module is gone and
intel-ucode/amd-ucode are no longer removed after install.
