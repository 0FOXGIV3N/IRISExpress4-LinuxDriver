# IRIScan Express 4 Native Linux Driver

Unofficial, independently developed native Linux support for the **IRIScan Express 4** document scanner (`USB 0a38:0161`). The project integrates the scanner with SANE and the existing GNOME/Pop!_OS **Document Scanner** application (`simple-scan`).

No Windows installation, Wine, virtual machine, OCR service, barcode recognizer, cloud service, or document-content extraction is required or included.

> This project is not affiliated with or endorsed by IRIS, Canon, Avision, the SANE project, or their respective owners. Product names are used only to identify compatible hardware.

## Compatibility

Successfully tested on two independent machines running:

- Pop!_OS 22.04 LTS, amd64
- SANE 1.1.1
- IRIScan Express 4
- USB VID:PID `0a38:0161`
- Scanner firmware revision `0.11`

Other Linux distributions, SANE releases, CPU architectures, and firmware revisions are currently unqualified.

## Supported functionality

- 300 DPI
- RGB 8-bit color
- Simplex sheet-fed scanning
- Automatic firmware end-of-paper detection
- Standard documents
- Long receipts
- Native SANE and Document Scanner integration
- Regular-user access through an exact device-specific udev rule
- Acquired image length demonstrated through approximately **21.17 inches**
- Configured maximum geometry of **36 inches / 914.4 mm**

The full 36-inch length has not yet been physically validated.

## Quick installation

### 1. Download the release files

```sh
wget https://github.com/0FOXGIV3N/IRISExpress4-LinuxDriver/releases/download/v0.1.1/iriscan-express4_0.1.1_amd64.deb
wget https://github.com/0FOXGIV3N/IRISExpress4-LinuxDriver/releases/download/v0.1.1/SHA256SUMS
```

### 2. Verify the installer

```sh
sha256sum -c SHA256SUMS --ignore-missing
```

Confirm that `iriscan-express4_0.1.1_amd64.deb` reports `OK`.

### 3. Inspect and install

```sh
dpkg-deb --info iriscan-express4_0.1.1_amd64.deb
dpkg-deb --contents iriscan-express4_0.1.1_amd64.deb
sudo apt install ./iriscan-express4_0.1.1_amd64.deb
```

Disconnect the scanner for at least 15 seconds, then reconnect it.

### 4. Verify regular-user detection

Run without `sudo`:

```sh
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

Expected device description:

```text
IRIS IRIScan Express 4
```

### 5. Scan

Launch **IRIScan Document Scanner** from the application menu, or run:

```sh
/opt/iriscan-express4/bin/iriscan-document-scanner
```

Recommended settings:

- Single page / simplex
- Color
- 300 DPI
- Automatic or maximum page size for receipts

Document Scanner provides PNG and JPEG export.

## Building from source

### Prerequisites

On Pop!_OS/Ubuntu 22.04:

```sh
sudo apt update
sudo apt install --no-install-recommends \
  build-essential binutils dpkg-dev git patch python3 tar gzip coreutils
```

Runtime packages used by the resulting installer:

```sh
sudo apt install libsane1 sane-utils simple-scan udev
```

### Clone

```sh
git clone https://github.com/0FOXGIV3N/IRISExpress4-LinuxDriver.git
cd IRISExpress4-LinuxDriver
```

### Verify the included upstream source

The redistributable pristine SANE source is included at:

```text
third_party/sane-backends_1.1.1.orig.tar.gz
```

Verify it:

```sh
(cd third_party && sha256sum -c SHA256SUMS)
```

Expected SHA-256:

```text
4caa9155b797e8b83abc88bcbfc8212155d388311c3ba077bbcf9c98ed78ca0e
```

### Build the Debian package and corresponding source

```sh
./build/build-package.sh
./build/build-source-archive.sh
```

Official release builds enforce the validated backend SHA-256 and stop if the
compiler output differs. A legitimate local build on another compiler or
distribution may continue explicitly in source-build mode:

```sh
IRISCAN_ALLOW_COMPILER_VARIANCE=1 ./build/build-package.sh
```

Source-build mode prints the expected and actual backend checksums. It does
not mean that the locally produced binary has received the release's hardware
validation; test it before installation or redistribution.

Expected outputs:

```text
dist/iriscan-express4_0.1.1_amd64.deb
dist/iriscan-express4_0.1.1_source.tar.gz
dist/SHA256SUMS
```

Verify package metadata and contents:

```sh
dpkg-deb --info dist/iriscan-express4_0.1.1_amd64.deb
dpkg-deb --contents dist/iriscan-express4_0.1.1_amd64.deb
(cd dist && sha256sum -c SHA256SUMS)
```

Install or remove with:

```sh
sudo apt install ./dist/iriscan-express4_0.1.1_amd64.deb
sudo apt remove iriscan-express4
```

The build is self-contained and requires no external project-specific build service or private dependency.

## Architecture

The scanner presents as a USB Mass Storage Bulk-Only Transport device with SCSI direct-access identity rather than the standard SCSI scanner peripheral type. The driver consists of a narrowly scoped adaptation of SANE's Avision backend:

1. **Identity isolation** — the Linux SG path admits direct-access type only when standard INQUIRY exactly matches vendor `IRIS`, product `IRIScanExpress4`, and firmware `0.11`.
2. **NovaTek transport** — Avision scanner commands are encapsulated through the scanner's NovaTek command and service-control protocol over SG_IO.
3. **Image streaming** — firmware image blocks are retrieved using the native C3 memory-read path, with firmware-provided addresses, bounded lengths, overflow checks, service locking, and exact transfer validation.
4. **Raster conversion** — firmware planar R/G/B channel lines are cropped and converted to interleaved RGB expected by SANE.
5. **Long-page geometry** — the exact scanner path advertises up to 914.4 mm at 300 DPI or below; firmware stage-3 EOP terminates shorter pages automatically.
6. **Isolated runtime** — the backend and SANE configuration live in `/opt/iriscan-express4`. Distribution SANE libraries and backends are not replaced.
7. **Permissions** — an exact `0a38:0161` udev rule grants active-seat access to the scanner's `scsi_generic` node without adding users to the `disk` group.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for further details.

## Troubleshooting

### Scanner is not detected

Optional troubleshooting tools:

```sh
sudo apt install lsscsi acl usbutils
```

```sh
lsusb -d 0a38:0161
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

If USB is present but SANE is not, disconnect for 15 seconds, reconnect, and rerun detection. Do not assume the scanner remains `/dev/sg1`.

### Permission denied

Find the current `sg` node and inspect its ACL:

```sh
lsscsi -g
getfacl /dev/sgN
```

The active desktop user should have `rw-`. Do **not** add the user to the `disk` group. Reconnect after installation so the packaged udev rule is applied.

### Initialization or transport failure

- Confirm firmware revision `0.11`.
- Close other scanner applications.
- Disconnect for 15 seconds and reconnect.
- Use the packaged launchers, not the distribution's unmodified Avision backend directly.

### Wrong application or settings

Launch `/opt/iriscan-express4/bin/iriscan-document-scanner`. Select Color, 300 DPI, simplex. Alternate modes are not qualified.

### Long document is truncated

Use automatic or maximum page size. Keep resolution at 300 DPI. The longest physically demonstrated image is approximately 21.17 inches; 36 inches is configured but unverified.

More guidance is in [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).
Security-specific behavior and the upstream `mktemp` assessment are documented
in [docs/SECURITY.md](docs/SECURITY.md).

## Known limitations

- A crooked or skewed image has been observed. Its frequency and cause have not been established.
- Automatic deskew is not implemented.
- Full 36-inch physical scanning is not validated.
- Alternate resolutions, grayscale, line-art, and duplex modes are not qualified.
- Mid-scan cancellation and recovery are not qualified.
- PNG/JPEG export is supplied by Document Scanner, not the backend.
- Other firmware revisions, distributions, SANE releases, and architectures are not qualified.

These limitations are intentionally not addressed in version 0.1.1.

## Uninstallation

```sh
sudo apt remove iriscan-express4
```

This removes the `/opt/iriscan-express4` runtime, desktop entry, isolated configuration, and device-specific udev rule. Distribution SANE packages and configuration remain intact.

## License, attribution, and contributions

The backend adaptation is distributed under the same GPL-2.0-or-later terms and SANE linking exception as the upstream SANE backend source. See [LICENSE](LICENSE) and [NOTICE](NOTICE). Upstream copyright and author notices remain in the patch and corresponding source.

Report issues through the repository's GitHub Issues page. Include distribution, architecture, SANE version, firmware revision, exact command, and sanitized logs. **Remove names, document contents, serial numbers, local paths, IP addresses, and other personal information before posting logs.**

Contributions should remain narrowly scoped, preserve device identity checks, and avoid proprietary code or data. Hardware support is unofficial and provided without warranty.