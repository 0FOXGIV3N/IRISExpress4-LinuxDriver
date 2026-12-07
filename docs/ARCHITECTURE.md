# Architecture

## Hardware interface

The IRIScan Express 4 enumerates as USB `0a38:0161` using Mass Storage Bulk-Only Transport. Linux binds it to `usb-storage`, exposing an SG descriptor. Standard SCSI INQUIRY identifies firmware 0.11 as `IRIS / IRIScanExpress4`, peripheral type 0 (direct access).

## SANE adaptation

The release applies two auditable patches to pristine SANE backends 1.1.1:

- `patches/sane-avision-novatek-v11.patch` implements exact identity isolation, 16-byte SG commands, NovaTek service control, C3 image streaming, and planar-to-interleaved RGB conversion.
- `patches/long-page-0.1.1.patch` raises the exact scanner's 300-DPI page geometry to 914.4 mm and sets the scan-window paper length. It rejects long geometry above 300 DPI.

No generic storage device is admitted. The SG exception requires peripheral type 0 plus exact vendor, product, and revision. The backend repeats identity and NOVA checks when opening the scanner.

## NovaTek transport

Avision CDBs are sent through the scanner's native NovaTek service protocol. Service locking and completion polling use monotonic deadlines. Firmware image-status records provide bounded image-memory addresses and lengths; the backend validates nonzero alignment, integer overflow, maximum block size, exact SG transfer size, and completion status before using C3 reads.

Firmware raster blocks contain three consecutive 2592-byte channel lines (R, G, B) per image row. The backend crops the 44-byte right padding and emits 2548-pixel interleaved RGB rows.

## Long pages

The original inquiry advertises 14 inches. Windows-driver capability data indicates 36-inch crop mode at 300 DPI. Version 0.1.1 advertises 914.4 mm only for the exact scanner at 300 DPI or below. Firmware stage-3 EOP determines actual page length. Physical acquisition is demonstrated through 21.17 inches; 36 inches remains unverified.

## Runtime isolation

The Debian package installs its backend and configuration under `/opt/iriscan-express4`. Launchers set an isolated SANE configuration and module path. Distribution SANE files are not overwritten. A VID:PID-specific udev rule grants active-seat access without `disk` group membership.
