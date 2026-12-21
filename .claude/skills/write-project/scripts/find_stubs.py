#!/usr/bin/env python3
"""List project posts in _posts/ that are stubs: front matter, a one-line
summary, the <style> block and the Project Overview table, with no real write-up
after the table.

Usage: python3 find_stubs.py [repo_root] [--threshold N]

Prints one line per post: STUB or full, the number of words after the overview
table, and the path. Reports only; never edits.
"""
import re
import sys
from pathlib import Path


def body_after_overview(text):
    # Drop front matter.
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    body = text[m.end():] if m else text
    body = re.sub(r"<style>.*?</style>", "", body, flags=re.S)
    idx = body.find("# Project Overview")
    if idx == -1:
        # No overview table: everything after the first paragraph counts.
        parts = body.strip().split("\n\n", 1)
        return parts[1] if len(parts) > 1 else ""
    after = body[idx:].split("\n", 1)[1] if "\n" in body[idx:] else ""
    # Drop the table rows.
    lines = [l for l in after.splitlines() if not l.lstrip().startswith("|")]
    return "\n".join(lines)


def main():
    args = sys.argv[1:]
    threshold = 80
    if "--threshold" in args:
        i = args.index("--threshold")
        threshold = int(args[i + 1])
        del args[i:i + 2]
    repo = Path(args[0]) if args else Path(".")
    posts = sorted((repo / "_posts").glob("*.md"))
    for p in posts:
        text = p.read_text(encoding="utf-8")
        rest = body_after_overview(text)
        words = len(re.findall(r"[A-Za-z0-9']+", rest))
        has_sections = bool(re.search(r"^#{1,3} ", rest, re.M))
        status = "STUB" if words < threshold and not has_sections else "full"
        print(f"{status:4}  {words:5} words after overview  {p.relative_to(repo)}")


if __name__ == "__main__":
    main()
