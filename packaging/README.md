# Debian packaging

`build/build-package.sh` creates an amd64 Debian package for Pop!_OS/Ubuntu 22.04. The package installs an isolated backend under `/opt/iriscan-express4`, a desktop launcher, and one exact VID:PID udev rule. It does not overwrite distribution SANE files.

The build uses only allowlisted repository files and the included pristine SANE source. It verifies the backend against `build/VALIDATED_BACKEND_SHA256` before packaging.

Checksum enforcement is strict by default for official release builds. Local
builds with a different compiler may explicitly set
`IRISCAN_ALLOW_COMPILER_VARIANCE=1`; the resulting binary is not represented
as the validated official backend.

Inspect before installation:

```sh
dpkg-deb --info dist/iriscan-express4_0.1.1_amd64.deb
dpkg-deb --contents dist/iriscan-express4_0.1.1_amd64.deb
rm -rf /tmp/iriscan-control
dpkg-deb --control dist/iriscan-express4_0.1.1_amd64.deb /tmp/iriscan-control
cat /tmp/iriscan-control/postinst
cat /tmp/iriscan-control/postrm
```

The maintainer scripts only reload udev rules, trigger `scsi_generic`, and refresh the desktop database when those tools exist.
