# Troubleshooting and known limitations

## Logs

```sh
systemctl --user status iriscan-one-touch.service --no-pager
journalctl --user -u iriscan-one-touch.service -n 100 --no-pager
```

Useful states:

- `monitoring`: ready for a physical button press;
- `scanner-waiting`: scanner absent or temporarily owned;
- `scanner-recovered`: scanner rediscovered and opened;
- `scan-started`: acquisition in progress;
- `scan-saved`: validated final output published.

## Scanner not found

```sh
lsusb -d 0a38:0161
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

Never assume `/dev/sg1`; USB reconnection may assign another SG path. Do not add
the user to the `disk` group and do not detach the kernel storage driver.

## Controller already running

Only one user controller may run. Check:

```sh
systemctl --user status iriscan-one-touch.service --no-pager
```

Stop the service before a foreground controller:

```sh
systemctl --user stop iriscan-one-touch.service
```

## Document Scanner launch failure from a confined terminal

Use the ownership helper:

```sh
/opt/iriscan-express4/bin/iriscan-document-scanner-handoff
```

It unsets `GDK_PIXBUF_MODULE_FILE`, `GDK_PIXBUF_MODULEDIR`, `GTK_PATH`,
`GTK_EXE_PREFIX`, `GTK_DATA_PREFIX`, and `LD_LIBRARY_PATH` before invoking the
packaged GUI. Evidence does not isolate one variable as the sole cause.

## Direct scanimage PNG failure

Do not replace the controller's PPM acquisition with `scanimage --format=png`.
The target scanimage frontend cannot correctly finalize direct PNG for this
variable-height ADF path and may report `No IDATs written into file`. The
controller intentionally acquires PPM first and converts afterward.

## Development unit shadows packaged unit

```sh
systemctl --user cat iriscan-one-touch.service
```

If the first path is under `$HOME/.config/systemd/user`, follow the migration
procedure in `INSTALL-UPGRADE.md`. The package never deletes a user unit.

## Known limitations

- 300 DPI, 8-bit RGB, simplex, ADF Front only.
- No OCR, barcode processing, image enhancement, deskew, grayscale, duplex, or
  additional resolution qualification.
- Automatic login startup is opt-in.
- Startup after a later login and operation across logout/reboot are not
  accepted release evidence.
- Concurrent Document Scanner and controller use is unsupported; use explicit
  ownership handoff.
- Monitoring-time USB recovery is supported; disconnect during active
  acquisition is not accepted.
- Physical long-page acquisition was previously demonstrated through about
  21.17 inches. The configured 36-inch maximum is not physically accepted.
- M13 automatic scans produced heights of 5634, 5636, and 5628 pixels at 300
  DPI for a document reported longer than regular paper format; exact physical
  length and edge-to-edge reproduction were not established.
- JPEG is optional and depends on an existing local converter.
- No network transfer, cloud processing, OCR, or content extraction is used.
