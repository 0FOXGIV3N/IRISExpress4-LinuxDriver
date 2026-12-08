# IRIScan Express 4 Linux Driver 0.1.2

## Summary

Version 0.1.2 retains the exact hardware-validated 0.1.1 backend and adds an
opt-in standalone physical-button scanning workflow for regular desktop users.
It requires no development workspace or agent software.

## Added

- Physical-button monitoring through the existing SANE Avision `message` option.
- Automatic 300-DPI RGB simplex acquisition using the validated PPM/EOP path.
- Lossless PNG conversion and validation using Python standard libraries.
- Optional JPEG conversion through an existing local converter.
- Configurable destination, filename prefix, and output format.
- Atomic no-overwrite publication and preservation of valid PPM on conversion
  failure.
- Continuous foreground controller with duplicate-instance prevention.
- Disabled-by-default systemd user service and journal logging.
- Monitoring-time USB disconnect detection, stale-handle release, and dynamic
  scanner rediscovery.
- Manual Document Scanner ownership handoff helper with the accepted confined
  terminal GTK environment workaround.
- Verified-backup migration helper for replacing a user-local development unit
  with the packaged user unit while preserving active and enabled states.

## Preserved

- Exact validated backend SHA-256:
  `2ce0d445c53a05dc3b944341c5524d7441d5a4c90d945cd60c72fbf24c5fb975`.
- Isolated `/opt/iriscan-express4` runtime.
- Existing manual Document Scanner and scanimage launchers.
- Device-specific regular-user udev access.
- Public v0.1.1 as the stable rollback release.

## Hardware evidence

- Physical button detection produced one event per reported test action without
  observed false triggers in M13.1.
- Foreground and background one-touch acquisition and saving were accepted.
- Monitoring-time USB removal, waiting, recovery, and post-reconnect acquisition
  were accepted without controller restart.
- Explicit manual ownership handoff, manual saving, resumed monitoring, and a
  later automatic PNG save were accepted.
- Three automatic images measured 2548 x 5634, 2548 x 5636, and 2548 x 5628 at
  300 DPI for a document reported longer than regular paper format.
- Upgrade from v0.1.1, downgrade to v0.1.1, v0.1.1 removal, fresh v0.1.2
  installation, disabled-by-default behavior, and scanned-document checksum
  preservation were accepted on a second physical Pop!_OS 22.04 machine.
- Automatic startup after reboot/login and a post-reboot 2548 x 5631 PNG were
  accepted on that machine.
- The final fresh-install smoke test produced a 2548 x 5633, 21,369,118-byte
  PNG at 300 DPI and returned to monitoring.

No exact physical length, edge-to-edge result, SG renumbering within one running
session, full 36-inch scan, active-scan disconnect recovery, optional JPEG
hardware acceptance, or concurrent ownership is claimed.

## Upgrade behavior

Installation does not enable or start the user service. User configuration and
scanned documents are outside package ownership and are preserved. A prior
user-level development unit must be migrated manually because it shadows the
packaged unit.

## Remaining lifecycle limitations

- Direct removal of v0.1.2 was not tested.
- Manual acquisition after rollback was not explicitly confirmed.
- User configuration preservation was not checksum-verified.
- Fresh installation used an existing operating system rather than a pristine
  OS image.
