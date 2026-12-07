# Installation and removal

## Install release artifact

```sh
sha256sum -c SHA256SUMS --ignore-missing
dpkg-deb --info iriscan-express4_0.1.1_amd64.deb
dpkg-deb --contents iriscan-express4_0.1.1_amd64.deb
sudo apt install ./iriscan-express4_0.1.1_amd64.deb
```

Reconnect the scanner, then run as the desktop user:

```sh
/opt/iriscan-express4/bin/iriscan-scanimage -L
/opt/iriscan-express4/bin/iriscan-document-scanner
```

Use Color, 300 DPI, simplex, and automatic page size.

## Files installed

- `/opt/iriscan-express4`: backend, launchers, isolated SANE configuration, documentation, and corresponding source
- `/lib/udev/rules.d/70-iriscan-express4.rules`: exact USB permission rule
- `/usr/share/applications/iriscan-document-scanner.desktop`: application launcher

Distribution SANE files are not changed.

## Remove

```sh
sudo apt remove iriscan-express4
```

The package's `/opt` tree, udev rule, and desktop entry are removed. Distribution SANE remains installed and unchanged.
