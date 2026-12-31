#!/bin/bash
# Shrink every image in a folder whose longest side is over 2400 px, in place.
# Same name and format; smaller images are left alone (sips -Z would enlarge them).
# Usage: shrink_images.sh <image-folder> <backup-folder>
set -euo pipefail
[ $# -eq 2 ] || { echo "usage: $0 <image-folder> <backup-folder>" >&2; exit 2; }
[ -d "$1" ] || { echo "no such folder: $1" >&2; exit 2; }
mkdir -p "$2"
export MAX=2400 BACKUP="$2"

shrink() {
  f="$1"; name=$(basename "$f")
  if ls -lO "$f" | grep -q dataless; then
    echo "SKIP  $name: iCloud placeholder, download it first"; return 0
  fi
  size=$(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixel/ && $2+0>m {m=$2+0} END {print m+0}')
  if [ "$size" -eq 0 ]; then echo "ERROR $name: can't read its dimensions"; return 1; fi
  [ "$size" -gt "$MAX" ] || return 0
  # Never replace an existing backup: it may be the only full-size copy.
  [ -e "$BACKUP/$name" ] || cp -p "$f" "$BACKUP/$name"
  before=$(stat -f %z "$f")
  tmp="$BACKUP/.new-$name"
  sips -Z "$MAX" "$f" --out "$tmp" >/dev/null
  [ -s "$tmp" ] || { echo "ERROR $name: resize failed, original kept"; return 1; }
  cat "$tmp" > "$f"; rm "$tmp"
  echo "OK    $name: ${size}px, $((before/1024)) KB -> $(($(stat -f %z "$f")/1024)) KB"
}
export -f shrink

find "$1" -maxdepth 1 -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' \) -print0 |
  xargs -0 -P 4 -I{} bash -c 'set -e; shrink "$1"' _ {}
