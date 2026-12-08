# Changelog

## 0.1.2 — release candidate

- Add opt-in physical-button scanning.
- Add automatic local PNG output and optional JPEG output.
- Add user configuration for destination, format, and filename prefix.
- Add continuous controller and disabled-by-default systemd user service.
- Add monitoring-time USB recovery and dynamic SANE rediscovery.
- Add explicit manual Document Scanner ownership handoff.
- Add safe development-service migration with state restoration and rollback.
- Route the desktop-menu launcher through ownership handoff.
- Preserve the exact 0.1.1 scanner backend and manual workflow.

## 0.1.1

- Add validated long-page support with automatic firmware EOP.
- Package the isolated native SANE backend and launchers under `/opt`.

## 0.1.0

- Initial private working native 300-DPI RGB simplex implementation.
