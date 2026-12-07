#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
WORK="$ROOT/build/work"
SRC="$WORK/src"
OBJ="$WORK/obj"
PKG="$ROOT/build/package-root"
DIST="$ROOT/dist"
OUT="$DIST/iriscan-express4_0.1.1_amd64.deb"
PREFIX=/opt/iriscan-express4
EPOCH=1796601600

export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=$EPOCH
rm -rf "$WORK" "$PKG"
mkdir -p "$SRC" "$OBJ" "$DIST" \
  "$PKG/DEBIAN" "$PKG$PREFIX/bin" "$PKG$PREFIX/lib/sane" \
  "$PKG$PREFIX/etc/sane.d" "$PKG$PREFIX/share/doc" \
  "$PKG$PREFIX/share/source" "$PKG/usr/share/applications" \
  "$PKG/lib/udev/rules.d"

tar -xzf "$ROOT/third_party/sane-backends_1.1.1.orig.tar.gz" -C "$SRC" --strip-components=1
(cd "$SRC" && patch -p1 --forward --batch < "$ROOT/patches/sane-avision-novatek-v11.patch")
(cd "$SRC" && patch -p1 --forward --batch < "$ROOT/patches/long-page-0.1.1.patch")
cp "$ROOT/build/config.h.linux-amd64" "$SRC/include/sane/config.h"

COMMON='-std=gnu99 -O2 -fPIC -Iinclude -Iinclude/sane -Ibackend -DHAVE_CONFIG_H -ffile-prefix-map='"$ROOT"'=/usr/src/IRISExpress4-LinuxDriver'
(cd "$SRC" && gcc $COMMON -DBACKEND_NAME=avision -c backend/avision.c -o "$OBJ/avision.o")
(cd "$SRC" && gcc $COMMON -DBACKEND_NAME=avision -c backend/stubs.c -o "$OBJ/stubs.o")
for f in \
  sanei/sanei_init_debug.c sanei/sanei_constrain_value.c \
  sanei/sanei_config.c sanei/sanei_config2.c backend/sane_strstatus.c \
  sanei/sanei_usb.c sanei/sanei_thread.c sanei/sanei_scsi.c
do
  name=$(basename "${f%.c}")
  (cd "$SRC" && gcc $COMMON -c "$f" -o "$OBJ/$name.o")
done

gcc -shared -Wl,-soname,libsane-avision.so.1 -Wl,--build-id=sha1 \
  -o "$PKG$PREFIX/lib/sane/libsane-avision.so.1.1.1" \
  "$OBJ"/*.o -lm -lpthread -ldl
ln -s libsane-avision.so.1.1.1 "$PKG$PREFIX/lib/sane/libsane-avision.so.1"
ln -s libsane-avision.so.1 "$PKG$PREFIX/lib/sane/libsane-avision.so"

expected=$(cat "$ROOT/build/VALIDATED_BACKEND_SHA256")
actual=$(sha256sum "$PKG$PREFIX/lib/sane/libsane-avision.so.1.1.1" | cut -d' ' -f1)
if [ "$actual" != "$expected" ]; then
  if [ "${IRISCAN_ALLOW_COMPILER_VARIANCE:-0}" = 1 ]; then
    printf 'WARNING: backend checksum differs from the official validated build\nexpected: %s\nactual:   %s\ncontinuing in source-build mode\n' "$expected" "$actual" >&2
  else
    printf 'backend checksum mismatch\nexpected: %s\nactual:   %s\nset IRISCAN_ALLOW_COMPILER_VARIANCE=1 only for a local source build\n' "$expected" "$actual" >&2
    exit 1
  fi
fi

cp "$ROOT/launcher/iriscan-document-scanner" "$PKG$PREFIX/bin/"
cp "$ROOT/launcher/iriscan-scanimage" "$PKG$PREFIX/bin/"
chmod 0755 "$PKG$PREFIX/bin/iriscan-document-scanner" "$PKG$PREFIX/bin/iriscan-scanimage"
cp "$ROOT/config/dll.conf" "$ROOT/config/avision.conf" "$PKG$PREFIX/etc/sane.d/"
cp "$ROOT/README.md" "$ROOT/CHANGELOG.md" "$ROOT/LICENSE" "$ROOT/NOTICE" "$PKG$PREFIX/share/doc/"
cp "$ROOT/docs/ARCHITECTURE.md" "$ROOT/docs/BUILD.md" "$ROOT/docs/INSTALL.md" \
  "$ROOT/docs/TROUBLESHOOTING.md" "$ROOT/docs/COMPATIBILITY.md" \
  "$ROOT/docs/SECURITY.md" "$PKG$PREFIX/share/doc/"
cp "$ROOT/release/RELEASE_NOTES.md" "$PKG$PREFIX/share/doc/"
cp "$ROOT/udev/70-iriscan-express4.rules" "$PKG/lib/udev/rules.d/"
cp "$ROOT/launcher/iriscan-document-scanner.desktop" "$PKG/usr/share/applications/"

sh "$ROOT/build/build-source-archive.sh"
cp "$DIST/iriscan-express4_0.1.1_source.tar.gz" "$PKG$PREFIX/share/source/"

cat > "$PKG/DEBIAN/control" <<'EOF'
Package: iriscan-express4
Version: 0.1.1
Section: graphics
Priority: optional
Architecture: amd64
Maintainer: 0FOXGIV3N
Depends: libc6 (>= 2.35), libsane1 (>= 1.1.1), sane-utils, simple-scan, udev
Description: Unofficial native SANE backend for IRIScan Express 4
 Supports firmware 0.11 with 300 DPI, 8-bit RGB, simplex scanning,
 automatic end-of-paper detection, and long-page geometry.
 Installs in /opt and does not replace distribution SANE libraries.
EOF

cat > "$PKG/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
if command -v udevadm >/dev/null 2>&1; then
  udevadm control --reload-rules || true
  udevadm trigger --subsystem-match=scsi_generic || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database /usr/share/applications || true
fi
exit 0
EOF
cat > "$PKG/DEBIAN/postrm" <<'EOF'
#!/bin/sh
set -e
if command -v udevadm >/dev/null 2>&1; then
  udevadm control --reload-rules || true
  udevadm trigger --subsystem-match=scsi_generic || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database /usr/share/applications || true
fi
exit 0
EOF
chmod 0755 "$PKG/DEBIAN/postinst" "$PKG/DEBIAN/postrm"

(
  cd "$PKG"
  md5sum \
    opt/iriscan-express4/bin/iriscan-document-scanner \
    opt/iriscan-express4/bin/iriscan-scanimage \
    opt/iriscan-express4/lib/sane/libsane-avision.so.1.1.1 \
    opt/iriscan-express4/etc/sane.d/dll.conf \
    opt/iriscan-express4/etc/sane.d/avision.conf \
    opt/iriscan-express4/share/doc/README.md \
    opt/iriscan-express4/share/doc/CHANGELOG.md \
    opt/iriscan-express4/share/doc/LICENSE \
    opt/iriscan-express4/share/doc/NOTICE \
    opt/iriscan-express4/share/doc/ARCHITECTURE.md \
    opt/iriscan-express4/share/doc/BUILD.md \
    opt/iriscan-express4/share/doc/INSTALL.md \
    opt/iriscan-express4/share/doc/TROUBLESHOOTING.md \
    opt/iriscan-express4/share/doc/COMPATIBILITY.md \
    opt/iriscan-express4/share/doc/SECURITY.md \
    opt/iriscan-express4/share/doc/RELEASE_NOTES.md \
    opt/iriscan-express4/share/source/iriscan-express4_0.1.1_source.tar.gz \
    lib/udev/rules.d/70-iriscan-express4.rules \
    usr/share/applications/iriscan-document-scanner.desktop \
    > DEBIAN/md5sums
)

python3 - "$PKG" "$EPOCH" <<'PY'
import os, sys
root, timestamp = sys.argv[1], int(sys.argv[2])
for directory, subdirs, files in os.walk(root):
    os.utime(directory, (timestamp, timestamp), follow_symlinks=False)
    for name in subdirs + files:
        os.utime(os.path.join(directory, name), (timestamp, timestamp), follow_symlinks=False)
PY

rm -f "$OUT"
dpkg-deb --root-owner-group --build -Zxz -z9 "$PKG" "$OUT"
(
  cd "$DIST"
  sha256sum iriscan-express4_0.1.1_amd64.deb \
    iriscan-express4_0.1.1_source.tar.gz > SHA256SUMS
)
sha256sum "$OUT"
