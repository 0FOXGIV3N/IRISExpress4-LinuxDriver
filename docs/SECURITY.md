# Security notes

## Device isolation

The package grants active-seat access only to USB `0a38:0161` `scsi_generic` devices. The backend additionally requires exact standard-INQUIRY identity `IRIS / IRIScanExpress4 / 0.11` and successful NOVA presence before any tunneled scanner command. It does not grant general disk access or add users to the `disk` group.

## Upstream `mktemp` linker warning

The linker reports an existing use of `mktemp` in the upstream Avision backend function `sane_avision_open`. It is in the ADF offset-compensation branch that prepares `/tmp/avision-offtmp-XXXXXX` for scanners requiring duplex/front/rear offset correction.

For the supported IRIScan Express 4 path:

- the model table has zero front, rear, duplex, and first-page offsets;
- the device is simplex, not interlaced duplex;
- `adf_offset_compensation` remains false;
- the `mktemp` branch is not reached during the validated scanning flow.

If reached for a different Avision model, `mktemp` creates only a name and is susceptible to the standard temporary-file race before later file creation. The packaged application runs as the regular desktop user, not setuid or root, so impact is limited to that user's permissions, but it remains undesirable upstream behavior.

Assessment: this is not a publication blocker for the exact identity-gated IRIScan Express 4 release. It is a documented upstream issue. No source change is included in 0.1.1 because the validated driver was frozen and no fix was authorized.

This assessment is limited to the supported IRIScan Express 4 execution path.
It is not a general security review of the complete upstream Avision backend
and does not assert that unrelated Avision code paths are vulnerability-free.

## Reporting vulnerabilities

Open a GitHub issue containing only sanitized technical details. Remove document data, usernames, local paths, serial numbers, addresses, tokens, and credentials before posting.
