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
