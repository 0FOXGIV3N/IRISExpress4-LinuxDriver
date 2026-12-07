# Troubleshooting

Optional diagnostic commands in this guide are provided by:

```sh
sudo apt install lsscsi acl usbutils
```

## Scanner not visible over USB

```sh
lsusb -d 0a38:0161
```

Disconnect it for 15 seconds, reconnect, and try another direct USB port/cable. Avoid assuming a stable `/dev/sgN` number.

## SANE does not list the scanner

```sh
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

Use the packaged command or desktop launcher so the isolated backend is loaded. Confirm firmware revision 0.11 and close other scanner programs.

## Permission denied

```sh
lsscsi -g
getfacl /dev/sgN
```

Reconnect after package installation. The active desktop user needs `rw-` via `uaccess`. Never add the user to `disk`.

## Initialization or lock failure

Close all scanner applications, disconnect for 15 seconds, reconnect, then retry. If reporting an issue, include a sanitized backend log and the exact sequence of actions.

## Wrong color, repeated lines, or corrupted image

Use only Color, RGB 8-bit, 300 DPI, simplex, through the packaged launcher. Other modes are not qualified.

## Long receipt is truncated

Select automatic or maximum page size and 300 DPI. Confirm the 0.1.1 package is installed. Physical validation currently extends to 21.17 inches, not the full configured 36 inches.

## Image is crooked or skewed

A crooked or skewed image has been observed. Its frequency and cause have not
been established. Automatic deskew is not implemented. Verify paper guides and
feed alignment; report reproducible examples without attaching private
document content.

## Reporting safely

Redact document data, names, usernames, local paths, serial numbers, IP addresses, and tokens from logs before opening a public issue. Never upload raw scans unless they contain only synthetic, non-private test patterns.

## Long receipts stop at approximately 14 inches

An older manually installed backend or user-local desktop
launcher may take precedence over the packaged driver.

Verify the installed package:

    dpkg-query -W iriscan-express4

Close all running Document Scanner instances and launch
the packaged application directly:

    /opt/iriscan-express4/bin/iriscan-document-scanner

If this resolves the problem, inspect any older user-local
launcher and desktop entry. Back them up before removing
them from the application search path.

Use the packaged scanimage utility to identify the scanner:

    /opt/iriscan-express4/bin/iriscan-scanimage -L

At 300 DPI, the extended backend advertises a maximum
scan height of 914.4 mm. The full 36-inch physical
scanning length remains unqualified.

If detection fails after installation, disconnect the
scanner for 15 seconds and reconnect it before retrying.

Do not run the scanning application as root.
