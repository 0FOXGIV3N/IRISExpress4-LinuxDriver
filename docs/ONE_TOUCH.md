# One-touch and manual scanning

## Manual Document Scanner

The installed desktop-menu entry launches the ownership handoff helper, so
ordinary menu launches receive the same stop/manual-scan/resume behavior as the
command below.

For explicit scanner ownership handoff, use:

```sh
/opt/iriscan-express4/bin/iriscan-document-scanner-handoff
```

If the one-touch user service is active, the helper stops it before opening the
packaged Document Scanner and starts it again after the GUI closes. It never
forces scanner locks. If service stop fails, it refuses concurrent GUI launch.

The helper also unsets the group of GTK/library environment variables associated
with the validated Ghostty Snap launch workaround. No single variable is
identified as the sole cause.

Fallback:

```sh
systemctl --user stop iriscan-one-touch.service
/opt/iriscan-express4/bin/iriscan-document-scanner
# Close Document Scanner completely.
systemctl --user start iriscan-one-touch.service
```

Concurrent GUI and automatic-controller ownership is not supported.

## Foreground one-touch scanning

```sh
/opt/iriscan-express4/bin/iriscan-one-touch
```

The controller runs until Ctrl-C. Insert a document and press the physical
button. It acquires validated variable-height PPM through scanimage, converts to
the configured output, validates conversion, atomically publishes the file, and
returns to monitoring.

Bounded test:

```sh
/opt/iriscan-express4/bin/iriscan-one-touch --max-scans 2
```

Only one controller instance can run for a user.

## Background service

The package installs but does not enable or start:

```text
/usr/lib/systemd/user/iriscan-one-touch.service
```

Commands:

```sh
systemctl --user daemon-reload
systemctl --user start iriscan-one-touch.service
systemctl --user stop iriscan-one-touch.service
systemctl --user restart iriscan-one-touch.service
systemctl --user status iriscan-one-touch.service
journalctl --user -u iriscan-one-touch.service -n 100 --no-pager
```

Optional startup at login, only with explicit user approval:

```sh
systemctl --user enable iriscan-one-touch.service
```

Disable startup and stop:

```sh
systemctl --user disable --now iriscan-one-touch.service
```

No system service, root daemon, or lingering configuration is required.
Operation across logout/reboot has not been accepted as part of this release.

## Output configuration

Default configuration:

```ini
[output]
destination = ~/Documents/Scans
format = png
prefix = Scan
```

Supported output formats are `png` and `jpeg` (`jpg` is accepted as an alias).
PNG uses Python's standard library and is the default. JPEG requires an already
installed `magick`, `convert`, or `pnmtojpeg` utility.

The complete PPM acquisition is retained until conversion validates. Final
files never overwrite existing files. Conversion failure preserves a hidden,
mode-0600 PPM and reports its path.

Command-line overrides:

```sh
/opt/iriscan-express4/bin/iriscan-one-touch \
  --destination "$HOME/Documents/Receipts" \
  --format png \
  --prefix Receipt
```

## USB recovery

The controller may start with the scanner disconnected. It waits without a busy
loop, then rediscovers the scanner by vendor/model after reconnection. It does
not assume a fixed `/dev/sgN` path. During monitoring it checks the SG device and
sysfs presence independently of button-option responses, releases stale handles,
and resumes after reconnection.

Disconnect during active acquisition remains a failure condition. Reconnect and
restart the scan after the controller returns to monitoring.
