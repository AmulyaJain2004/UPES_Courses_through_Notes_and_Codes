#!/usr/bin/env bash
# Installs a pinned d2 (the diagram tool used by sync_content) into web/.tools/d2,
# checked against the release's published SHA-256. Used by Render, Vercel and CI
# builds (Linux x86_64). Elsewhere, install d2 yourself and set D2_BINARY.
set -euo pipefail

D2_VERSION="v0.11.0"
D2_SHA256="ea30b3d25ff70632f54f57d53970c8e782d50ae5448f3328897feea1fc280460"

WEB_DIRECTORY="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="$WEB_DIRECTORY/.tools/d2"

if [ -x "$TARGET/bin/d2" ] && [ "$("$TARGET/bin/d2" --version)" = "${D2_VERSION#v}" ]; then
  echo "d2 ${D2_VERSION} already installed in $TARGET"
  exit 0
fi

if [ "$(uname -s)-$(uname -m)" != "Linux-x86_64" ]; then
  echo "install_d2.sh only supports Linux x86_64. Install d2 ${D2_VERSION} from" >&2
  echo "https://github.com/d2lang/d2/releases and set D2_BINARY to its path." >&2
  exit 1
fi

ARCHIVE="$(mktemp)"
trap 'rm -f "$ARCHIVE"' EXIT
curl -fsSL -o "$ARCHIVE" \
  "https://github.com/d2lang/d2/releases/download/${D2_VERSION}/d2-${D2_VERSION}-linux-amd64.tar.gz"
echo "${D2_SHA256}  ${ARCHIVE}" | sha256sum --check --quiet -
rm -rf "$TARGET"
mkdir -p "$TARGET"
tar -xzf "$ARCHIVE" -C "$TARGET" --strip-components=1
echo "Installed d2 $("$TARGET/bin/d2" --version) in $TARGET"
