# Compatibility and limitations

## Validated platform

- Physical Pop!_OS 22.04 LTS amd64 systems
- SANE 1.1.1 runtime
- IRIScan Express 4 USB `0a38:0161`
- Firmware revision `0.11`

Version 0.1.2 upgrade, fresh installation on an existing OS, downgrade, service
startup, reboot/login startup, physical-button acquisition, desktop ownership
handoff, and monitoring-time USB recovery were accepted on physical hardware.
The scanner appeared as `/dev/sg0` on one machine and `/dev/sg1` on another.

## Validated functions

- 300 DPI, RGB 8-bit, simplex, ADF Front
- Regular-user SANE and Document Scanner operation
- Physical-button event detection
- Automatic local PNG saving
- Continuous foreground and systemd-user operation
- Start without scanner, wait, rediscover, and acquire after connection
- Monitoring-time USB disconnect and recovery
- Manual Document Scanner ownership handoff and automatic monitoring resume
- Automatic startup after reboot and login on the second physical machine
- Standard documents and documents reported longer than regular paper format
- Previous long-page acquisition through approximately 21.17 inches

Accepted automatic image dimensions include 2548 x 5631 and 2548 x 5633 pixels
at 300 DPI. Exact physical length and edge-to-edge reproduction were not
established from those results.

## Configured but not fully validated

- 36-inch / 914.4-mm maximum geometry

## Known limitations

- Direct removal of v0.1.2 was not part of physical lifecycle acceptance.
- Manual acquisition after rollback was not explicitly confirmed.
- User configuration preservation was not checksum-verified during lifecycle
  acceptance; scanned document checksums were preserved.
- Fresh installation was performed on an existing OS, not a pristine OS.
- SG renumbering within one running session remains untested.
- Disconnect during active acquisition remains untested.
- Optional JPEG hardware acceptance remains untested.
- Concurrent scanner ownership is unsupported; use the ownership helper.
- Other distributions, architectures, firmware revisions, and SANE releases
  are unqualified.
- Alternate resolutions, grayscale, line-art, and duplex are unqualified.
- Automatic deskew and image enhancement are not implemented.
- Full 36-inch physical scanning remains untested.

A crooked or skewed image was observed during earlier driver work. Its frequency
and cause were not established, and no correction is claimed.
