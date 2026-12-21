#!/usr/bin/env python3
"""Sync reading.md with the completed books in Jess's Microsoft To Do "Books" list.

The script does not talk to Microsoft itself. Claude fetches the tasks through
the Composio MCP connection and saves the raw responses to a JSON file, or the
user pastes a list. Both sources end up in the same pasted-list format:

    ## Completed
    ### 2026
    - [x] Five Ways to Forgiveness (2015) — 2026-12-16

The script then rebuilds the whole table from that list. A full rebuild picks up
retrospective renames and date fixes. Rows are sorted newest first.

Usage:
  sync_reading.py --composio FILE   # Composio fetch (format: see SKILL.md)
  sync_reading.py --paste FILE      # pasted list ("-" reads stdin)
  ... --write                       # write reading.md (default: dry run)
  ... --write --confirm-remove      # required as well when there are REMOVE lines

On any doubt about the source (failed call, broken pagination, missing dates,
no books), it exits non-zero and writes nothing. A failed fetch is never
treated as an empty list.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
READING = REPO / "reading.md"
TABLE_HEADER = "| Book | Date finished |"
TABLE_RULE = "|:-----|--------------:|"
TABLE_END = "{: .reading-table}"
SEP = " — "  # em dash with spaces, between title and date in the pasted format
PASTE_LINE = re.compile(r"^\s*[-*]\s*\[([ xX])\]\s*(.*?)\s*$")


def die(msg):
    sys.exit(f"ABORT: {msg}\nNothing was written.")


# ---------- source: Composio responses -> pasted-list text ----------

def _norm_list_name(name):
    # "📚 Books" -> "books": drop emoji/punctuation and spaces, ignore case.
    return re.sub(r"[^\w]", "", name, flags=re.UNICODE).lower()


def composio_to_paste(doc, list_name):
    """Validate a saved Composio fetch and convert it to pasted-list text."""
    lst = doc.get("list") or {}
    if not lst.get("id") or not lst.get("display_name"):
        die('Composio file has no "list" with "id" and "display_name".')
    if _norm_list_name(lst["display_name"]) != _norm_list_name(list_name):
        die(f'Composio file is for list {lst["display_name"]!r}, not {list_name!r}.')

    pages = doc.get("task_pages")
    if not isinstance(pages, list) or not pages:
        die('Composio file has no "task_pages": the task fetch failed or was not saved.')

    tasks, seen_ids, prev_next = [], set(), None
    for i, page in enumerate(pages, 1):
        resp = page.get("response") or {}
        if resp.get("successful") is not True or resp.get("error"):
            die(f"task page {i} was not successful: {resp.get('error')!r}")
        data = resp.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            die(f"task page {i} has no items list.")
        sent = page.get("cursor_sent")
        if i == 1 and sent:
            die("task page 1 was requested with a cursor, so earlier pages are missing.")
        if i > 1 and sent != prev_next:
            die(f"task page {i} was requested with a cursor that is not page {i - 1}'s next_cursor.")
        prev_next = data.get("next_cursor")
        if i < len(pages) and not prev_next:
            die(f"task page {i} has no next_cursor but more pages follow; pages are out of order.")
        for t in data["items"]:
            tid = t.get("id")
            if tid:
                if tid in seen_ids:
                    die(f"task {t.get('title')!r} appears on two pages; pagination is inconsistent.")
                seen_ids.add(tid)
            tasks.append(t)
    last = pages[-1]["response"]["data"]
    if last.get("next_cursor") or last.get("has_more"):
        die("the last saved page still has a next_cursor / has_more: pagination is incomplete.")

    entries = []
    for t in tasks:
        title = t.get("title")
        if not isinstance(title, str) or not title.strip():
            die(f"a task has no title: {t!r}")
        if "\n" in title or "\r" in title:
            die(f"task title contains a line break: {title!r}")
        if t.get("status") != "completed":
            die(f"task {title!r} has status {t.get('status')!r}; fetch with filter status eq 'completed'.")
        raw = (t.get("completed_date_time") or {}).get("date_time")
        if not raw:
            die(f"completed task {title!r} has no completedDateTime.")
        due = (t.get("due_date_time") or {}).get("date_time")
        try:
            if due:
                # Finish date = due date when there is one (Jess sets it to the day she
                # finished when logging a book late). To Do stores it as local midnight
                # converted to UTC (e.g. 2026-08-30T23:00 for Aug 31 in BST), so round to
                # the nearest midnight.
                date = (dt.datetime.fromisoformat(due[:19]) + dt.timedelta(hours=12)).date()
            else:
                # completedDateTime holds the completion *date* (time zeroed, in UTC).
                date = dt.date.fromisoformat(raw[:10])
        except ValueError:
            die(f"task {title!r} has an unreadable date (due {due!r}, completed {raw!r}).")
        entries.append((title.strip(), date, t.get("last_modified_date_time") or ""))

    if not entries:
        die("the Books list returned no completed tasks. Refusing to empty the reading list.")

    # Newest first; same-day ties: most recently modified first, then title.
    entries.sort(key=lambda e: e[0].lower())
    entries.sort(key=lambda e: e[2], reverse=True)
    entries.sort(key=lambda e: e[1], reverse=True)
    out, year = ["## Completed"], None
    for title, date, _ in entries:
        if date.year != year:
            year = date.year
            out.append(f"### {year}")
        out.append(f"- [x] {title}{SEP}{date.isoformat()}")
    return "\n".join(out) + "\n"


# ---------- pasted-list text -> books ----------

def parse_paste(text):
    """Return [(title, date)] in paste order. Incomplete '- [ ]' lines are ignored."""
    books = []
    for n, line in enumerate(text.splitlines(), 1):
        m = PASTE_LINE.match(line)
        if not m or m.group(1) == " ":
            continue
        body = m.group(2)
        if SEP not in body:
            die(f"line {n} has no completion date: {line.strip()!r}")
        title, date_s = body.rsplit(SEP, 1)
        try:
            date = dt.date.fromisoformat(date_s.strip())
        except ValueError:
            die(f"line {n} has an unreadable date {date_s!r}: {line.strip()!r}")
        if not title.strip():
            die(f"line {n} has no title: {line.strip()!r}")
        books.append((title.strip(), date))
    if not books:
        die("no completed books ('- [x] Title — YYYY-MM-DD') found in the list.")
    # Stable sort: newest first, keeping the list's own order for same-day books.
    books.sort(key=lambda b: b[1], reverse=True)
    return books


# ---------- reading.md ----------

def read_current():
    """Read reading.md, falling back to git HEAD if it's an iCloud placeholder."""
    flags = subprocess.run(["ls", "-lO", str(READING)], capture_output=True, text=True).stdout
    if "dataless" in flags:
        print("note: reading.md is an iCloud placeholder; using the git HEAD copy as the base", file=sys.stderr)
        return subprocess.run(["git", "-C", str(REPO), "show", "HEAD:reading.md"],
                              capture_output=True, text=True, check=True, timeout=60).stdout
    return READING.read_text()


def fmt_date(d):
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def parse_rows(lines):
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) == 2:
            rows.append((cells[0].replace("\\|", "|"), cells[1]))
    return rows


def _lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def is_typo_fix(site, src):
    """True if the site title is a small spelling/capitalization fix of the source title
    (e.g. Anandmath -> Anandamath, Dispossesed -> Dispossessed, is -> Is).
    Changes to numbers (years, trans. dates) are never typos."""
    if site == src or re.findall(r"\d+", site) != re.findall(r"\d+", src):
        return False
    return site.lower() == src.lower() or _lev(site.lower(), src.lower()) <= 2


def keep_site_spelling(books, old_rows):
    old_titles = [t for t, _ in old_rows]
    new_titles = {t for t, _ in books}
    kept, out = [], []
    for title, date in books:
        if title not in old_titles:
            match = next((s for s in old_titles if s not in new_titles and is_typo_fix(s, title)), None)
            if match:
                kept.append((match, title))
                new_titles.add(match)
                title = match
        out.append((title, date))
    return out, kept


def build(text, books):
    lines = text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip().startswith("| Book"))
        end = next(i for i, l in enumerate(lines) if i > start and l.strip() == TABLE_END)
    except StopIteration:
        die("could not find the reading table (| Book | ... {: .reading-table}) in reading.md")
    old_rows = parse_rows(lines[start + 2:end])
    books, kept = keep_site_spelling(books, old_rows)
    new_rows = [(t, fmt_date(d)) for t, d in books]
    table = [TABLE_HEADER, TABLE_RULE] + [f"| {t.replace('|', chr(92) + '|')} | {d} |" for t, d in new_rows]
    out = "\n".join(lines[:start] + table + lines[end:]) + "\n"
    return out, old_rows, new_rows, kept


def report(old_rows, new_rows, kept, source):
    old, new = dict(old_rows), dict(new_rows)
    added = [(t, d) for t, d in new_rows if t not in old]
    removed = [(t, d) for t, d in old_rows if t not in new]
    redated = [(t, old[t], new[t]) for t, _ in new_rows if t in old and old[t] != new[t]]
    # Pair up likely renames: removed + added with the same date.
    renamed = []
    for r in list(removed):
        for a in added:
            if a[1] == r[1]:
                renamed.append((r[0], a[0], a[1]))
                removed.remove(r)
                added.remove(a)
                break
    print(f"{source}: {len(new_rows)} completed books | site currently: {len(old_rows)} rows")
    for t, d in added:
        print(f"  + ADD      {t}  ({d})")
    for o, n, d in renamed:
        print(f"  ~ RENAME   {o}  ->  {n}  ({d})")
    for t, o, n in redated:
        print(f"  ~ REDATE   {t}: {o} -> {n}")
    for t, d in removed:
        print(f"  - REMOVE   {t}  ({d})  [on site, not in the completed list]")
    for site, src in kept:
        print(f"  = KEEP     {site}  [site spelling kept; source has {src!r}]")
    order_changed = [t for t, _ in old_rows if t in new] != [t for t, _ in new_rows if t in old]
    if order_changed:
        print("  ~ order of existing rows changed")
    changed = bool(added or removed or renamed or redated or order_changed)
    if not changed:
        print("  (no changes)")
    return changed, bool(removed)


def write_atomic(content):
    # Replace via a temp file + rename so an iCloud placeholder never has to download first.
    fd, tmp = tempfile.mkstemp(dir=REPO, prefix=".reading.", suffix=".md")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(content)
        os.chmod(tmp, 0o644)
        os.replace(tmp, READING)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--composio", metavar="FILE", help="saved Composio To Do fetch (JSON)")
    src.add_argument("--paste", metavar="FILE", help='pasted completed list ("-" for stdin)')
    ap.add_argument("--list", default="Books", help="To Do list name the Composio file must match")
    ap.add_argument("--write", action="store_true", help="write reading.md (default is a dry run)")
    ap.add_argument("--confirm-remove", action="store_true", help="allow --write to drop REMOVE rows")
    ap.add_argument("--show-paste", action="store_true", help="print the converted pasted list")
    args = ap.parse_args()

    if args.composio:
        try:
            doc = json.loads(Path(args.composio).read_text())
        except (OSError, ValueError) as e:
            die(f"cannot read Composio file {args.composio}: {e}")
        paste, source = composio_to_paste(doc, args.list), "To Do (Composio)"
    else:
        paste = sys.stdin.read() if args.paste == "-" else Path(args.paste).read_text()
        source = "Pasted list"
    if args.show_paste:
        print(paste)

    books = parse_paste(paste)
    content, old_rows, new_rows, kept = build(read_current(), books)
    changed, has_removals = report(old_rows, new_rows, kept, source)
    if not changed:
        return
    if not args.write:
        print("Dry run: nothing written. Re-run with --write to apply.")
    elif has_removals and not args.confirm_remove:
        die("there are REMOVE lines. Confirm them with the user, then add --confirm-remove.")
    else:
        write_atomic(content)
        print(f"Wrote {READING}")


if __name__ == "__main__":
    main()
