# Public compatibility and limitations

Validated on two independent Pop!_OS 22.04 LTS amd64 systems with IRIScan Express 4 firmware 0.11.

Validated functions:

- 300 DPI RGB 8-bit simplex scans
- regular-user SANE and Document Scanner operation
- standard documents
- automatic firmware end-of-page detection
- three consecutive mixed-length scans
- standard scan after long-page scans
- acquired length through approximately 21.17 inches

Configured but not fully validated:

- 36-inch / 914.4-mm maximum geometry

Unqualified:

- other distributions and architectures
- other firmware revisions
- alternate resolutions
- grayscale, line-art, and duplex
- mid-scan cancellation and recovery
- automatic deskew

A crooked or skewed image has been observed. Its frequency and cause have not
been established. No correction is claimed in this release.
