#!/usr/bin/env python3
"""Add image tags, each with a placeholder caption, to dated update drafts. Only ever inserts lines.

Usage: add_images.py [--dry-run] [draft.md ...]   (default: all of _drafts/)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif"}
NAME = re.compile(r"(\d{4})-(\d{2})-\d{2}-([a-z]+)\.md")
PLACEHOLDER = "/assets/images/updates/year/month/image.png"


def natural(name):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", name.lower())]


def process(draft, dry_run):
    match = NAME.fullmatch(draft.name)
    if not match:
        print(f"{draft.name}: skipped (no YYYY-MM-DD-month.md name)")
        return
    url = "/assets/images/updates/{}/{}-{}/".format(*match.groups())
    folder = ROOT / url.strip("/")
    if not folder.is_dir():
        print(f"{draft.name}: skipped (no folder {url})")
        return

    with draft.open(encoding="utf-8", newline="") as f:
        text = f.read()
    files = sorted(
        (p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")),
        key=natural,
    )
    other = [n for n in files if Path(n).suffix.lower() not in IMAGE_EXTS]
    new = [n for n in files if n not in other and url + n not in text]
    if other:
        print(f"{draft.name}: not web images, no tag added: {', '.join(other)}")
    if not new:
        print(f"{draft.name}: nothing to add")
        return

    tags = "\n\n".join(
        f"![no-alignment]({{{{ '{url}{n}' | absolute_url }}}})\n*Caption.*" for n in new
    )
    lines = text.splitlines(keepends=True)
    at = next((i + 1 for i, l in enumerate(lines) if PLACEHOLDER in l), None)
    if at is None:
        at = len(lines)
    else:
        while at < len(lines) and lines[at].strip():  # past the caption
            at += 1
    before, after = "".join(lines[:at]), "".join(lines[at:])
    gap = "\n" if before.endswith("\n") else "\n\n"
    result = before + gap + tags + "\n" + after

    if not dry_run:
        with draft.open("w", encoding="utf-8", newline="") as f:
            f.write(result)
    print(f"{draft.name}: {'would add' if dry_run else 'added'} {len(new)}: {', '.join(new)}")


args = sys.argv[1:]
dry = "--dry-run" in args
paths = [Path(a) for a in args if a != "--dry-run"]
for path in paths or sorted((ROOT / "_drafts").glob("*.md")):
    process(path, dry)
