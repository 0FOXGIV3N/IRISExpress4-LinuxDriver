# IRIScan Express 4 0.1.2 installation, upgrade, removal, and rollback

## Supported release scope

- Pop!_OS 22.04 amd64
- IRIScan Express 4 USB `0a38:0161`
- 300 DPI, 8-bit RGB, simplex, ADF Front
- automatic firmware end of paper
- configured maximum length 914.4 mm / 36 inches
- physical long-page evidence remains limited to the lengths documented in the
  release notes

The package installs an isolated runtime under `/opt/iriscan-express4`, one
desktop entry, one device-specific udev rule, and a disabled systemd user unit.
It does not replace distribution SANE libraries or configuration.

## Fresh installation

Inspect before installation:

```sh
dpkg-deb --info iriscan-express4_0.1.2_amd64.deb
dpkg-deb --contents iriscan-express4_0.1.2_amd64.deb
sha256sum -c iriscan-express4_0.1.2_amd64.deb.sha256
```

Install only after review:

```sh
sudo apt install ./iriscan-express4_0.1.2_amd64.deb
```

Reconnect the scanner, then verify as the regular desktop user:

```sh
/opt/iriscan-express4/bin/iriscan-scanimage -L
/opt/iriscan-express4/bin/iriscan-one-touch --max-scans 1
```

The second command is a foreground test: insert a document and press the
physical button once.

## Upgrade from 0.1.1

```sh
sudo apt install ./iriscan-express4_0.1.2_amd64.deb
```

The upgrade does not delete or replace:

- `$HOME/.config/iriscan-express4/one-touch.conf`;
- `$HOME/Documents/Scans` or another configured destination;
- existing user documents;
- unrelated user systemd units.

Automatic scanning remains opt-in. Installing or upgrading does not enable or
start the user service.

## Development-service migration

A prior development unit under the user's systemd configuration takes
precedence over the packaged unit at
`/usr/lib/systemd/user/iriscan-one-touch.service`. An existing development
helper under `$HOME/.local/bin` can also shadow the packaged workflow when
invoked by name.

Do not migrate while a scan or another critical process is active. After the
0.1.2 package is installed, inspect the migration helper first:

```sh
less /opt/iriscan-express4/bin/iriscan-migrate-development-service
```

At a safe maintenance boundary, run:

```sh
/opt/iriscan-express4/bin/iriscan-migrate-development-service
```

The helper:

- records the original active and enabled states;
- creates and byte-verifies backups of the user unit and optional user helper
  before its first state-changing command;
- disables and stops the development unit, removing its startup symlink;
- aborts and restores the development setup if a later step fails;
- removes the verified user override and helper;
- reloads the user manager and requires the resolved fragment to be the
  packaged unit under `/usr/lib/systemd/user`;
- restores enabled, runtime-enabled, disabled, active, and inactive choices;
- rejects dangling startup symlinks;
- reports the permanent backup directory and final states.

Verify afterward:

```sh
systemctl --user show iriscan-one-touch.service -p FragmentPath --value
systemctl --user is-enabled iriscan-one-touch.service || true
systemctl --user is-active iriscan-one-touch.service || true
```

Migration is deliberately operator-invoked. Package installation never stops an
active development service or changes the user's startup choice.

## User configuration

The controller reads:

```text
${XDG_CONFIG_HOME:-$HOME/.config}/iriscan-express4/one-touch.conf
```

No file is required for defaults. To create one without replacing an existing
file:

```sh
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/iriscan-express4"
install -d -m 700 "$CONF_DIR"
test -e "$CONF_DIR/one-touch.conf" || \
  install -m 600 /opt/iriscan-express4/share/doc/one-touch.conf.example \
    "$CONF_DIR/one-touch.conf"
```

## Removal

At a safe maintenance boundary, stop and disable automatic scanning before
removing package files:

```sh
UNIT=iriscan-one-touch.service
systemctl --user disable --now "$UNIT"
test "$(systemctl --user is-active "$UNIT" 2>/dev/null || true)" != active
sudo apt remove iriscan-express4
systemctl --user daemon-reload
```

If a user-local development unit or helper still exists, back it up and remove
it separately before treating one-touch support as removed. Verify that no
startup symlink is dangling:

```sh
for link in "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"/*.wants/"$UNIT"; do
  test ! -L "$link" || test -e "$link"
done
```

Removal does not delete user configuration or scanned images.

## Rollback to 0.1.1

Keep the reviewed `iriscan-express4_0.1.1_amd64.deb` and its checksum available.
At a safe maintenance boundary:

```sh
UNIT=iriscan-one-touch.service
USER_UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
ROLLBACK_BACKUP="${XDG_DATA_HOME:-$HOME/.local/share}/iriscan-express4/rollback-0.1.1"

systemctl --user disable --now "$UNIT"
test "$(systemctl --user is-active "$UNIT" 2>/dev/null || true)" != active

mkdir -p "$ROLLBACK_BACKUP"
if test -e "$USER_UNIT_DIR/$UNIT" || test -L "$USER_UNIT_DIR/$UNIT"; then
  cp -a "$USER_UNIT_DIR/$UNIT" "$ROLLBACK_BACKUP/$UNIT.user-override"
  cmp -s "$USER_UNIT_DIR/$UNIT" "$ROLLBACK_BACKUP/$UNIT.user-override"
  rm -f "$USER_UNIT_DIR/$UNIT"
fi
if test -e "$HOME/.local/bin/iriscan-document-scanner-handoff" || \
   test -L "$HOME/.local/bin/iriscan-document-scanner-handoff"; then
  cp -a "$HOME/.local/bin/iriscan-document-scanner-handoff" \
    "$ROLLBACK_BACKUP/iriscan-document-scanner-handoff.user"
  cmp -s "$HOME/.local/bin/iriscan-document-scanner-handoff" \
    "$ROLLBACK_BACKUP/iriscan-document-scanner-handoff.user"
  rm -f "$HOME/.local/bin/iriscan-document-scanner-handoff"
fi

sha256sum -c iriscan-express4_0.1.1_amd64.deb.sha256
sudo apt install --allow-downgrades ./iriscan-express4_0.1.1_amd64.deb
systemctl --user daemon-reload
```

Verify no controller remains active and no dangling startup link exists:

```sh
test "$(systemctl --user is-active "$UNIT" 2>/dev/null || true)" != active
for link in "$USER_UNIT_DIR"/*.wants/"$UNIT"; do
  test ! -L "$link" || test -e "$link"
done
/opt/iriscan-express4/bin/iriscan-scanimage -L
```

Version 0.1.1 does not provide the packaged one-touch user service. User
configuration and scans remain untouched and may be retained for a future
upgrade. The validated manual Document Scanner workflow remains the fallback.
