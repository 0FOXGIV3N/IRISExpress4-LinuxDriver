# Build guide

## Supported build host

Pop!_OS 22.04 or Ubuntu 22.04, amd64.

## Dependencies

```sh
sudo apt update
sudo apt install --no-install-recommends \
  build-essential binutils dpkg-dev git patch python3 tar gzip coreutils
```

## Inputs

The repository includes the pristine upstream archive and checksum:

```sh
(cd third_party && sha256sum -c SHA256SUMS)
```

No proprietary Windows component is needed or accepted by the build.

## Build

```sh
./build/build-package.sh
./build/build-source-archive.sh
```

The default is strict release mode: `build-package.sh` requires the backend to
match `build/VALIDATED_BACKEND_SHA256` byte-for-byte. This protects official
reproducible artifacts.

Different GCC/binutils versions can legitimately produce different bytes from
the same source. For a local, non-official source build, opt in explicitly:

```sh
IRISCAN_ALLOW_COMPILER_VARIANCE=1 ./build/build-package.sh
```

The script reports both checksums and continues. Such a binary is not the
hardware-validated official build and must be tested independently.

Outputs:

```text
dist/iriscan-express4_0.1.1_amd64.deb
dist/iriscan-express4_0.1.1_source.tar.gz
dist/SHA256SUMS
```

## Verification

```sh
(cd dist && sha256sum -c SHA256SUMS)
dpkg-deb --info dist/iriscan-express4_0.1.1_amd64.deb
dpkg-deb --contents dist/iriscan-express4_0.1.1_amd64.deb
rm -rf /tmp/iriscan-control
dpkg-deb --control dist/iriscan-express4_0.1.1_amd64.deb /tmp/iriscan-control
less /tmp/iriscan-control/postinst
less /tmp/iriscan-control/postrm
```

The packaged backend SHA-256 must equal the value recorded in `build/VALIDATED_BACKEND_SHA256`.

## Reproducibility

Scripts normalize archive ownership, ordering, timestamps, paths, and gzip metadata. Running both scripts twice from unchanged sources should produce identical SHA-256 values.
