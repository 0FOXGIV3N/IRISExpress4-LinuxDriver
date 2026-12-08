# Build and reproducibility guide

## Supported build host

Pop!_OS 22.04 or Ubuntu 22.04, amd64, using the toolchain documented by the
corresponding-source archive.

## Dependencies

```sh
sudo apt update
sudo apt install --no-install-recommends \
  build-essential binutils dpkg-dev patch python3 tar gzip coreutils
```

No proprietary Windows component or network build service is used.

## Accepted source and artifacts

```text
dist/iriscan-express4_0.1.2_amd64.deb
dist/iriscan-express4_0.1.2_source.tar.gz
dist/SHA256SUMS
```

Verify first:

```sh
(cd dist && sha256sum -c SHA256SUMS)
```

Accepted identities:

```text
cd642b68683c5df61ebdced3b272ec47832e089454838e6248d265204a1d9664  iriscan-express4_0.1.2_amd64.deb
af36e5ba9cf4e856e6ecde14f616465a75fc3dcc033fba6b8caed8b5a6aeabe2  iriscan-express4_0.1.2_source.tar.gz
```

## Byte-identical verification

```sh
./build/build-package.sh
./build/build-source-archive.sh
```

The scripts:

1. verify the accepted corresponding-source archive;
2. extract it under `build/work-v0.1.2-*`;
3. run its self-contained build scripts;
4. compare rebuilt outputs byte-for-byte with accepted release assets;
5. fail if any byte differs.

The backend build also enforces:

```text
2ce0d445c53a05dc3b944341c5524d7441d5a4c90d945cd60c72fbf24c5fb975
```

## Inspection

```sh
dpkg-deb --info dist/iriscan-express4_0.1.2_amd64.deb
dpkg-deb --contents dist/iriscan-express4_0.1.2_amd64.deb
rm -rf /tmp/iriscan-control
dpkg-deb --control dist/iriscan-express4_0.1.2_amd64.deb /tmp/iriscan-control
less /tmp/iriscan-control/postinst
less /tmp/iriscan-control/postrm
```

Maintainer scripts reload the exact udev rule and desktop database when those
tools exist. They do not start or enable the user service.

## Visible runtime source

The repository exposes one-touch source under `controller/`, `launcher/`,
`systemd/`, and `tools/`. The release source archive is the authoritative,
self-contained corresponding source for the exact binary artifact.
