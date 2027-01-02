#!/usr/bin/env python3
"""Mechanical checks for a monthly update (draft or published).

Usage: python3 check_update.py <path-to-update.md> [--repo <repo-root>]

Prints a report of problems (ERROR = will break or look broken on the site,
WARN = probably wrong / still draft-like, INFO = for awareness). Exit code 1
if any ERROR was found. It never modifies files.
"""
import argparse
import calendar
import os
import re
import sys

MONTHS = [m.lower() for m in calendar.month_name if m]
IMG_RE = re.compile(r"!\[([^\]]*)\]\((.*?)\)\s*$")
GOOD_IMG_RE = re.compile(
    r"^!\[no-alignment\]\(\{\{ '(/assets/images/updates/(\d{4})/((?:\d{2}-)?[a-z]+)/([^']+))' \| absolute_url \}\}\)$"
)
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
WARN_MB, MAX_MB = 50, 100  # GitHub warns >50 MB and rejects >100 MB per file


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--repo", default=os.getcwd())
    a = ap.parse_args()
    repo = a.repo
    text = open(a.path, encoding="utf-8").read()
    lines = text.split("\n")
    problems = []

    def p(level, lineno, msg):
        problems.append((level, lineno, msg))

    fname = os.path.basename(a.path)
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})-([a-z]+)\.md$", fname)
    year = month = img_month = None
    if not m:
        p("ERROR", 0, f"filename '{fname}' is not YYYY-MM-DD-<month>.md")
    else:
        y, mo, d, name = int(m[1]), int(m[2]), int(m[3]), m[4]
        year, month = y, name
        img_month = f"{mo:02d}-{name}"  # image folder, e.g. 04-april
        last = calendar.monthrange(y, mo)[1]
        if d != last:
            p("ERROR", 0, f"filename day {d:02d} should be the last day of the month ({last:02d})")
        if MONTHS[mo - 1] != name:
            p("ERROR", 0, f"filename month word '{name}' does not match month {mo:02d} ({MONTHS[mo - 1]})")

    # Front matter
    if lines[0] != "---":
        p("ERROR", 1, "file must start with '---' front matter")
        fm_end = 0
    else:
        try:
            fm_end = lines.index("---", 1)
        except ValueError:
            p("ERROR", 1, "front matter is not closed with '---'")
            fm_end = 0
        fm = "\n".join(lines[1:fm_end])
        t = re.search(r'^title:\s*"(\d{4}) ([A-Za-z]+)"\s*$', fm, re.M)
        if not t:
            p("ERROR", 2, 'front matter needs title: "YYYY Month"')
        elif year and (int(t[1]) != year or t[2].lower() != month):
            p("ERROR", 2, f"title '{t[1]} {t[2]}' does not match filename ({year} {month})")
        if not re.search(r"^last_modified_at:\s*\d{4}-\d{2}-\d{2}\s*$", fm, re.M):
            p("WARN", 2, "front matter should have last_modified_at: YYYY-MM-DD")

    body = lines[fm_end + 1:]
    off = fm_end + 2  # 1-based line number of body[0]

    # Opening quote
    first = next(((i, l) for i, l in enumerate(body) if l.strip()), (None, ""))
    if not re.match(r"^\*“.+”\*$", first[1].strip()):
        p("WARN", (first[0] or 0) + off, "first body line should be an italic quote: *“...”*")

    # Style block
    if ".responsive-video" not in text or text.count("<style>") != 1 or text.count("</style>") != 1:
        p("WARN", 0, "expected exactly one <style> block with .responsive-video rules")

    # Balanced HTML tags
    for tag in ("div", "iframe", "style"):
        o = len(re.findall(rf"<{tag}\b", text))
        c = len(re.findall(rf"</{tag}>", text))
        if o != c:
            p("ERROR", 0, f"unbalanced <{tag}>: {o} opening vs {c} closing")

    # Liquid: strict mode fails the build on bad tags
    if text.count("{{") != text.count("}}"):
        p("ERROR", 0, "unbalanced {{ }} (Liquid strict mode will fail the build)")
    if text.count("{%") != text.count("%}"):
        p("ERROR", 0, "unbalanced {% %} (Liquid strict mode will fail the build)")

    referenced = set()
    in_style = False
    for i, line in enumerate(body):
        n = i + off
        s = line.strip()
        if "<style>" in s:
            in_style = True
        if "</style>" in s:
            in_style = False
            continue
        if in_style:
            continue

        if s.startswith("!["):
            g = GOOD_IMG_RE.match(s)
            if not g:
                p("ERROR", n, f"image line not in the standard form: {s}")
                im = IMG_RE.match(s)
                if im:
                    q = re.search(r"(/assets/[^'\")\s]+)", im[2])
                    if q:
                        referenced.add(q[1])
                        check_file(repo, q[1], n, p)
            else:
                url, iy, imon, f = g[1], g[2], g[3], g[4]
                referenced.add(url)
                if year and (int(iy) != year or imon != img_month):
                    p("ERROR", n, f"image is in {iy}/{imon}/ but should be in {year}/{img_month}/")
                if os.path.splitext(f)[1].lower() not in IMG_EXT:
                    p("ERROR", n, f"suspicious image extension: {f}")
                check_file(repo, url, n, p)
            nxt = body[i + 1].strip() if i + 1 < len(body) else ""
            if not nxt:
                p("WARN", n, "image has no caption line directly below it")
            elif nxt == "**" or nxt == "* *":
                p("WARN", n + 1, "empty caption '**': write one or delete the line")
            elif not re.match(r"^\*[^*].*[^*]\*$|^\*[^*]\*$", nxt):
                p("WARN", n + 1, "caption should be a single italic line: *Caption.*")
            continue

        if re.match(r"^#{1,6}[^# ]", s):
            p("ERROR", n, "heading needs a space after #")
        if re.match(r"^#{3,}\s", s):
            p("INFO", n, "### or deeper heading (updates normally use only # and ##)")
        if re.match(r"^[-*+]\s+\S", s):
            p("WARN", n, f"bullet point (often a leftover draft note): {s[:70]}")
        if "<iframe" in s:
            v = re.search(r'src="https://player\.vimeo\.com/video/(\d+)"', s)
            if not v:
                p("WARN", n, "iframe is not a standard Vimeo embed")
            prev = body[i - 1].strip() if i else ""
            if prev != '<div class="responsive-video">':
                p("ERROR", n, "iframe should sit directly inside <div class=\"responsive-video\">")
            if 'title="' not in s:
                p("WARN", n, "iframe has no title attribute")
        for lk in re.finditer(r"\]\((https?://jess-rapson\.com/updates/([^)/]+)/?)\)", line):
            if not os.path.exists(os.path.join(repo, "_updates", lk[2] + ".md")):
                p("ERROR", n, f"link to an update that doesn't exist: {lk[1]}")
        for lk in re.finditer(r"\]\(([^)]*)\)", line):
            u = lk[1]
            if u.startswith("/updates/") or u.startswith("updates/"):
                p("WARN", n, f"use a full https://jess-rapson.com URL for update links: {u}")
            if " " in u.strip() and not u.startswith("{{"):
                p("ERROR", n, f"link URL contains a space: {u}")
        if re.search(r"\]\s+\(", line):
            p("ERROR", n, "space between ] and ( breaks the link")
        if re.search(r"\b(TODO|TBD|XXX|FIXME)\b|\?\?\?", line):
            p("WARN", n, f"placeholder text: {s[:70]}")
        if re.search(r"https?://\S+", line) and not re.search(r"\]\(https?://|src=\"https?://", line):
            p("INFO", n, "bare URL (not a Markdown link)")
        if s.count("*") % 2 and not re.match(r"^[-*+]\s", s):
            p("WARN", n, "odd number of * (unclosed italics/bold?)")
        if s.count("[") != s.count("]") or s.count("(") != s.count(")"):
            p("WARN", n, "unbalanced brackets/parentheses")

    # Unreferenced images in this month's folder
    if year and month:
        folder = os.path.join(repo, "assets/images/updates", str(year), img_month)
        if os.path.isdir(folder):
            for f in sorted(os.listdir(folder)):
                if f.startswith("."):
                    continue
                url = f"/assets/images/updates/{year}/{img_month}/{f}"
                if url not in referenced:
                    p("INFO", 0, f"image in folder but not used in the post: {f}")
        else:
            p("ERROR", 0, f"image folder does not exist: assets/images/updates/{year}/{img_month}/")

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    problems.sort(key=lambda x: (order[x[0]], x[1]))
    if not problems:
        print("OK: no problems found")
    for lvl, n, msg in problems:
        print(f"{lvl:5} {'L' + str(n) if n else '   -':>5}  {msg}")
    sys.exit(1 if any(x[0] == "ERROR" for x in problems) else 0)


def check_file(repo, url, n, p):
    path = os.path.join(repo, url.lstrip("/"))
    folder, f = os.path.split(path)
    if not os.path.isdir(folder):
        p("ERROR", n, f"image folder missing: {os.path.relpath(folder, repo)}")
        return
    names = os.listdir(folder)
    if f in names:
        mb = os.path.getsize(path) / 1e6
        if mb > MAX_MB:
            p("ERROR", n, f"{f} is {mb:.0f} MB; GitHub rejects files over 100 MB")
        elif mb > WARN_MB:
            p("WARN", n, f"{f} is {mb:.0f} MB; GitHub warns over 50 MB and it will load slowly")
        return
    # Suggest the likely intended file (case mismatch, typo'd extension, etc.)
    stem = os.path.splitext(f)[0].lower()
    cands = [x for x in names if x.lower() == f.lower()] or \
            [x for x in names if os.path.splitext(x)[0].lower() == stem] or \
            [x for x in names if x.lower().startswith(stem[:4])]
    hint = f" (did you mean: {', '.join(cands)}?)" if cands else ""
    p("ERROR", n, f"image not found: {url}{hint}")


if __name__ == "__main__":
    main()
