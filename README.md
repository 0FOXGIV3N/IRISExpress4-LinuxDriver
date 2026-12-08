# IRIScan Express 4 Native Linux Driver

Unofficial native Linux support for the **IRIScan Express 4** document scanner
(`USB 0a38:0161`, validated firmware `0.11`). The project integrates with SANE,
GNOME/Pop!_OS Document Scanner, and an optional physical-button scanning
service.

No Windows runtime, Wine, virtual machine, OCR, barcode recognition, cloud
service, network transfer, or document-content extraction is included.

> This project is not affiliated with or endorsed by IRIS, Canon, Avision, the
> SANE project, or their respective owners.

## Validated platform and functions

- Pop!_OS 22.04 LTS, amd64
- SANE 1.1.1
- 300 DPI, RGB 8-bit, simplex, ADF Front
- Automatic firmware end-of-paper detection
- Standard documents and long receipts
- Physical-button detection and one-touch local saving
- Lossless PNG output; optional JPEG with an existing local converter
- Continuous foreground and systemd user operation
- Start while disconnected and monitoring-time USB recovery
- Dynamic scanner discovery without assuming a fixed `/dev/sgN`
- Explicit ownership handoff to Document Scanner
- Regular-user access without `disk` group membership

The exact validated backend is unchanged from v0.1.1:

```text
2ce0d445c53a05dc3b944341c5524d7441d5a4c90d945cd60c72fbf24c5fb975
```

## Install v0.1.2

Download these release assets:

```text
iriscan-express4_0.1.2_amd64.deb
iriscan-express4_0.1.2_source.tar.gz
SHA256SUMS
```

Verify and inspect before installation:

```sh
sha256sum -c SHA256SUMS --ignore-missing
dpkg-deb --info iriscan-express4_0.1.2_amd64.deb
dpkg-deb --contents iriscan-express4_0.1.2_amd64.deb
sudo apt install ./iriscan-express4_0.1.2_amd64.deb
```

Installation does not enable or start automatic scanning. Reconnect the scanner
and verify as the regular desktop user:

```sh
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

See [docs/INSTALL.md](docs/INSTALL.md) for fresh install, upgrade from v0.1.1,
development-unit migration, removal, and rollback.

## Manual scanning

Launch **IRIScan Document Scanner** from the desktop menu. The menu entry uses
the ownership-handoff helper: it stops automatic monitoring when active,
launches the packaged GUI, and resumes monitoring after the GUI closes.

Command-line equivalent:

```sh
/opt/iriscan-express4/bin/iriscan-document-scanner-handoff
```

## Physical-button scanning

Foreground test:

```sh
/opt/iriscan-express4/bin/iriscan-one-touch --max-scans 1
```

Insert a document and press the scanner button. The controller acquires through
the validated variable-height PPM path, converts and validates the configured
output, atomically saves it without overwriting files, and returns to monitoring.

Background service commands:

```sh
systemctl --user daemon-reload
systemctl --user start iriscan-one-touch.service
systemctl --user status iriscan-one-touch.service
journalctl --user -u iriscan-one-touch.service -n 100 --no-pager
systemctl --user stop iriscan-one-touch.service
```

Optional startup at login, only with explicit user approval:

```sh
systemctl --user enable iriscan-one-touch.service
```

Default output configuration:

```ini
[output]
destination = ~/Documents/Scans
format = png
prefix = Scan
```

See [docs/ONE_TOUCH.md](docs/ONE_TOUCH.md) for configuration, JPEG support, USB
recovery, ownership handoff, and service operation.

## Upgrade and rollback

Normal upgrade from v0.1.1:

```sh
sudo apt install ./iriscan-express4_0.1.2_amd64.deb
```

User configuration and scanned documents are not package-owned. Public v0.1.1
is retained as the stable rollback release. Follow the verified backup and
service-cleanup procedure in [docs/INSTALL.md](docs/INSTALL.md) before downgrade.

## Build and corresponding source

The release includes the complete corresponding-source archive. Verify a
byte-identical rebuild with:

```sh
./build/build-package.sh
./build/build-source-archive.sh
```

These scripts extract the accepted corresponding source, rebuild in an isolated
work directory, and compare the results with the checked-in release assets.
See [docs/BUILD.md](docs/BUILD.md).

## Known limitations

- Full 36-inch physical scanning remains untested.
- Exact physical length and edge-to-edge reproduction were not established for
  the accepted long automatic documents.
- Disconnect during active acquisition is untested; monitoring-time recovery is
  supported.
- Actual SG renumbering within one running session is untested, though different
  physical machines used `/dev/sg0` and `/dev/sg1`.
- Optional JPEG hardware acceptance is untested.
- Concurrent scanner ownership is unsupported; use the handoff helper.
- Other firmware revisions, distributions, architectures, resolutions,
  grayscale, line-art, and duplex are unqualified.
- Deskew and image enhancement are not implemented.

See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) and
[docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Security and privacy

The package grants active-seat access only to USB `0a38:0161` and additionally
requires the exact scanner identity. It does not add users to the `disk` group
or replace distribution SANE. Scans remain local. See
[docs/SECURITY.md](docs/SECURITY.md).

## License

The SANE backend adaptation follows upstream GPL-2.0-or-later terms and the SANE
linking exception. Runtime helpers and release tooling are GPL-2.0-or-later.
See [LICENSE](LICENSE), [NOTICE](NOTICE), and `packaging/copyright`.
