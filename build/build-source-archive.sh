#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WORK="$ROOT/build/work-v0.1.2-source"
ACCEPTED="$ROOT/dist/iriscan-express4_0.1.2_source.tar.gz"
EXPECTED=af36e5ba9cf4e856e6ecde14f616465a75fc3dcc033fba6b8caed8b5a6aeabe2

actual=$(sha256sum "$ACCEPTED" | cut -d' ' -f1)
[ "$actual" = "$EXPECTED" ] || {
  printf 'accepted source checksum mismatch: %s\n' "$actual" >&2
  exit 1
}

rm -rf "$WORK"
mkdir -p "$WORK"
tar -xzf "$ACCEPTED" -C "$WORK"
SOURCE_ROOT="$WORK/iriscan-express4-0.1.2"
(cd "$SOURCE_ROOT" && ./packaging/build-source-0.1.2.sh)
cmp "$SOURCE_ROOT/iriscan-express4_0.1.2_source.tar.gz" "$ACCEPTED"
printf 'byte-identical source rebuild: %s\n' "$EXPECTED"
