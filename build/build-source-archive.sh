#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
STAGE="$ROOT/build/source-stage/IRISExpress4-LinuxDriver-0.1.1"
DIST="$ROOT/dist"
OUT="$DIST/iriscan-express4_0.1.1_source.tar.gz"
EPOCH=1796601600

rm -rf "$ROOT/build/source-stage"
mkdir -p "$STAGE/build" "$STAGE/config" "$STAGE/docs" \
  "$STAGE/launcher" "$STAGE/packaging" "$STAGE/patches" \
  "$STAGE/release" "$STAGE/third_party" "$STAGE/udev" "$DIST"
cp "$ROOT/README.md" "$ROOT/CHANGELOG.md" "$ROOT/LICENSE" "$ROOT/NOTICE" "$ROOT/.gitignore" "$STAGE/"
cp "$ROOT/build/build-package.sh" "$ROOT/build/build-source-archive.sh" \
  "$ROOT/build/config.h.linux-amd64" "$ROOT/build/VALIDATED_BACKEND_SHA256" "$STAGE/build/"
cp "$ROOT/config/dll.conf" "$ROOT/config/avision.conf" "$STAGE/config/"
cp "$ROOT/docs/ARCHITECTURE.md" "$ROOT/docs/BUILD.md" "$ROOT/docs/INSTALL.md" \
  "$ROOT/docs/TROUBLESHOOTING.md" "$ROOT/docs/COMPATIBILITY.md" \
  "$ROOT/docs/SECURITY.md" "$STAGE/docs/"
cp "$ROOT/launcher/iriscan-document-scanner" "$ROOT/launcher/iriscan-scanimage" \
  "$ROOT/launcher/iriscan-document-scanner.desktop" "$STAGE/launcher/"
cp "$ROOT/packaging/README.md" "$STAGE/packaging/"
cp "$ROOT/patches/sane-avision-novatek-v11.patch" "$ROOT/patches/long-page-0.1.1.patch" "$STAGE/patches/"
cp "$ROOT/release/RELEASE_NOTES.md" "$STAGE/release/"
cp "$ROOT/third_party/sane-backends_1.1.1.orig.tar.gz" "$ROOT/third_party/SHA256SUMS" "$STAGE/third_party/"
cp "$ROOT/udev/70-iriscan-express4.rules" "$STAGE/udev/"
chmod 0755 "$STAGE/build/build-package.sh" "$STAGE/build/build-source-archive.sh" \
  "$STAGE/launcher/iriscan-document-scanner" "$STAGE/launcher/iriscan-scanimage"

rm -f "$OUT"
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$EPOCH" \
  -C "$ROOT/build/source-stage" -cf - IRISExpress4-LinuxDriver-0.1.1 \
  | gzip -n -9 > "$OUT"
sha256sum "$OUT"
