#!/bin/bash
# Make every image in a folder web-ready, in place, keeping its name and format:
#  - shrink it if its longest side is over 2400 px (sips -Z would enlarge smaller ones)
#  - convert HDR (PQ/HLG profile) to sRGB, because HDR looks grey and dim on many desktops
# Usage: shrink_images.sh <image-folder> <backup-folder>
set -euo pipefail
[ $# -eq 2 ] || { echo "usage: $0 <image-folder> <backup-folder>" >&2; exit 2; }
[ -d "$1" ] || { echo "no such folder: $1" >&2; exit 2; }
mkdir -p "$2"
export MAX=2400 BACKUP="$2" SRGB="/System/Library/ColorSync/Profiles/sRGB Profile.icc"
[ -f "$SRGB" ] || { echo "sRGB profile not found: $SRGB" >&2; exit 2; }

shrink() {
  f="$1"; name=$(basename "$f")
  if ls -lO "$f" | grep -q dataless; then
    echo "SKIP  $name: iCloud placeholder, download it first"; return 0
  fi
  size=$(sips -g pixelWidth -g pixelHeight "$f" | awk '/pixel/ && $2+0>m {m=$2+0} END {print m+0}')
  if [ "$size" -eq 0 ]; then echo "ERROR $name: can't read its dimensions"; return 1; fi
  args=(); did=""
  if [ "$size" -gt "$MAX" ]; then args+=(-Z "$MAX"); did="shrunk from ${size}px"; fi
  if sips -g profile "$f" | grep -qE 'PQ|HLG|2100|Adaptive Gain'; then
    args+=(-m "$SRGB"); did="${did:+$did, }HDR to sRGB"
  fi
  [ ${#args[@]} -gt 0 ] || return 0
  # Never replace an existing backup: it may be the only full-size copy.
  [ -e "$BACKUP/$name" ] || cp -p "$f" "$BACKUP/$name"
  before=$(stat -f %z "$f")
  tmp="$BACKUP/.new-$name"
  sips "${args[@]}" "$f" --out "$tmp" >/dev/null
  [ -s "$tmp" ] || { echo "ERROR $name: conversion failed, original kept"; return 1; }
  cat "$tmp" > "$f"; rm "$tmp"
  echo "OK    $name: $did, $((before/1024)) KB -> $(($(stat -f %z "$f")/1024)) KB"
}
export -f shrink

find "$1" -maxdepth 1 -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' \) -print0 |
  xargs -0 -P 4 -I{} bash -c 'set -e; shrink "$1"' _ {}
