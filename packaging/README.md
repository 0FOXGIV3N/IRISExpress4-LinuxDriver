# v0.1.2 packaging

The accepted Debian package and corresponding source are under `dist/`.
`build/build-package.sh` and `build/build-source-archive.sh` perform
byte-identical rebuild checks from the accepted corresponding-source archive.

The package installs:

- isolated runtime under `/opt/iriscan-express4`;
- exact device-specific udev rule;
- desktop entry using manual ownership handoff;
- disabled systemd user unit under `/usr/lib/systemd/user`;
- complete corresponding source and public documentation.

Installation never starts or enables automatic scanning. User configuration and
scan destinations remain outside package ownership. See `docs/INSTALL.md` for
upgrade, migration, removal, and rollback.

Accepted backend SHA-256:

```text
2ce0d445c53a05dc3b944341c5524d7441d5a4c90d945cd60c72fbf24c5fb975
```
