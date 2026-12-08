#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WORK="$ROOT/build/work-v0.1.2-package"
SOURCE_ASSET="$ROOT/dist/iriscan-express4_0.1.2_source.tar.gz"
ACCEPTED="$ROOT/dist/iriscan-express4_0.1.2_amd64.deb"
EXPECTED_SOURCE=af36e5ba9cf4e856e6ecde14f616465a75fc3dcc033fba6b8caed8b5a6aeabe2
EXPECTED_PACKAGE=cd642b68683c5df61ebdced3b272ec47832e089454838e6248d265204a1d9664

actual=$(sha256sum "$SOURCE_ASSET" | cut -d' ' -f1)
[ "$actual" = "$EXPECTED_SOURCE" ] || {
  printf 'source checksum mismatch: %s\n' "$actual" >&2
  exit 1
}
actual=$(sha256sum "$ACCEPTED" | cut -d' ' -f1)
[ "$actual" = "$EXPECTED_PACKAGE" ] || {
  printf 'accepted package checksum mismatch: %s\n' "$actual" >&2
  exit 1
}

rm -rf "$WORK"
mkdir -p "$WORK"
tar -xzf "$SOURCE_ASSET" -C "$WORK"
SOURCE_ROOT="$WORK/iriscan-express4-0.1.2"
(cd "$SOURCE_ROOT" && ./packaging/build-package-0.1.2.sh)
cmp "$SOURCE_ROOT/iriscan-express4_0.1.2_amd64.deb" "$ACCEPTED"
printf 'byte-identical package rebuild: %s\n' "$EXPECTED_PACKAGE"
