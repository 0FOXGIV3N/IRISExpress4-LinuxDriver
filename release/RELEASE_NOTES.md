# IRIScan Express 4 Native Linux Driver 0.1.1

Initial public release of an unofficial native SANE backend for IRIScan Express 4 firmware 0.11.

## Highlights

- Pop!_OS 22.04 amd64 tested on two independent systems
- 300 DPI, RGB 8-bit, simplex
- Existing Document Scanner integration
- Regular-user access without `disk` group membership
- Automatic end-of-paper detection
- Standard documents and long receipts
- Long-page acquisition demonstrated through approximately 21.17 inches
- Configured maximum geometry of 36 inches (not physically validated at full length)
- Isolated `/opt` runtime that does not replace distribution SANE
- Reproducible Debian and corresponding-source artifacts

## Assets

- `iriscan-express4_0.1.1_amd64.deb`
- `iriscan-express4_0.1.1_source.tar.gz`
- `SHA256SUMS`

## Installation

```sh
sha256sum -c SHA256SUMS --ignore-missing
sudo apt install ./iriscan-express4_0.1.1_amd64.deb
```

Reconnect the scanner and launch **IRIScan Document Scanner**.

## Known limitations

Alternate modes, full 36-inch length, mid-scan cancellation, automatic deskew,
other firmware revisions, and other distributions are unqualified. A crooked
or skewed image has been observed; its frequency and cause are not established.

This project is unofficial and is not endorsed by IRIS, Canon, Avision, or SANE.
