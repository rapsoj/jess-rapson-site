#!/usr/bin/env python3
"""Sync travel.md with the "Cities" tab of Jess's Google Sheet of places visited.

The script does not talk to Google itself. Claude reads the tab through the Composio
MCP connection and saves the raw response to a JSON file (format: see SKILL.md). The
script then rebuilds the whole table from it, sorted A-Z ignoring accents.

Usage:
  sync_travel.py FILE                            # dry run
  sync_travel.py FILE --write                    # write travel.md
  sync_travel.py FILE --write --confirm-remove   # required when there are REMOVE lines

On any doubt about the fetch (failed call, wrong tab or columns, incomplete rows, no
places) it exits non-zero and writes nothing. A failed fetch is never treated as an
empty list. Small corrections the site already has (a spelling, a country's continent)
are kept and reported as KEEP.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
TRAVEL = REPO / "travel.md"
TAB = "Cities"
COLUMNS = ["City", "Country", "Continent"]
HEADER = "| City | Country | Continent |"
TABLE_END = "{: .reading-table}"
CONTINENTS = {"Africa", "Antarctica", "Asia", "Europe", "North America", "Oceania", "South America"}


def die(msg):
    sys.exit(f"ABORT: {msg}\nNothing was written.")


def key(s):
    """Compare and sort ignoring accents and case: Córdoba = cordoba."""
    s = unicodedata.normalize("NFD", s.replace("’", "'"))
    return "".join(c for c in s if not unicodedata.combining(c)).casefold().strip()


# ---------- sheet ----------

def load_sheet(path):
    try:
        resp = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die(f"cannot read {path}: {e}")
    if not isinstance(resp, dict) or resp.get("successful") is not True or resp.get("error"):
        die("the sheet read was not successful.")
    data = resp.get("data") or {}
    m = re.fullmatch(r"'?(.+?)'?!A1:C(\d+)", str(data.get("range")))
    if not m or m[1] != TAB:
        die(f"expected the range {TAB}!A:C, got {data.get('range')!r}.")
    values = data.get("values")
    if not isinstance(values, list) or not values:
        die("the response has no values.")
    if [str(c).strip() for c in values[0]] != COLUMNS:
        die(f"the first row should be {COLUMNS}, got {values[0]}.")
    if len(values) < int(m[2]):
        print(f"note: the tab has {m[2]} rows but {len(values)} were saved. Fine if the rest are blank; "
              "otherwise the copy is incomplete.")
    places, seen = [], set()
    for n, raw in enumerate(values[1:], 2):
        row = [unicodedata.normalize("NFC", str(c)).strip() for c in raw]
        if not any(row):
            continue
        if len(row) != 3 or not all(row):
            die(f"sheet row {n} doesn't have a city, country and continent: {raw}")
        if any("|" in c or "\n" in c for c in row):
            die(f"sheet row {n} contains a '|' or line break: {raw}")
        if row[2] not in CONTINENTS:
            die(f"sheet row {n} has an unknown continent: {raw}")
        k = (key(row[0]), key(row[1]))
        if k in seen:
            print(f"  = DUPLICATE  {row[0]} ({row[1]}) is in the sheet twice; listed once  [sheet row {n}]")
            continue
        seen.add(k)
        places.append(row)
    if not places:
        die("the sheet has no places. Refusing to empty the travel list.")
    return places


# ---------- travel.md ----------

def read_current():
    """Read travel.md, falling back to git HEAD if it's an iCloud placeholder."""
    flags = subprocess.run(["ls", "-lO", str(TRAVEL)], capture_output=True, text=True).stdout
    if "dataless" in flags:
        print("note: travel.md is an iCloud placeholder; using the git HEAD copy as the base", file=sys.stderr)
        return subprocess.run(["git", "-C", str(REPO), "show", "HEAD:travel.md"],
                              capture_output=True, text=True, check=True, timeout=60).stdout
    return TRAVEL.read_text(encoding="utf-8")


def parse_table(text):
    lines = text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == HEADER)
        end = next(i for i, l in enumerate(lines) if i > start and l.strip() == TABLE_END)
    except StopIteration:
        die(f"could not find the travel table ({HEADER} ... {TABLE_END}) in travel.md")
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines[start + 2:end]]
    bad = [r for r in rows if len(r) != 3 or not all(r)]
    if bad:
        die(f"travel.md has rows without exactly three filled cells: {bad}")
    return lines, start, end, rows


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def merge(places, old):
    """Apply the site's existing corrections to the sheet's rows, and report them."""
    sheet_keys = {(key(c), key(k)) for c, k, _ in places}
    by_key = {(key(c), key(k)): c for c, k, _ in old}
    spare = [r for r in old if (key(r[0]), key(r[1])) not in sheet_keys]
    conts = {}
    for _, k, cont in old:
        conts.setdefault(key(k), set()).add(cont)
    out, moved = [], {}
    for city, country, cont in places:
        k = (key(city), key(country))
        if k in by_key:
            name = by_key[k]  # same but for accents or case
        else:
            # A one- or two-letter difference within a country, on a name long enough to be
            # a typo rather than another place.
            name = next((r[0] for r in spare if key(r[1]) == k[1] and min(len(city), len(r[0])) >= 7
                         and lev(key(r[0]), k[0]) <= 2), city)
            spare = [r for r in spare if not (r[0] == name and key(r[1]) == k[1])]
        if name != city:
            print(f"  = KEEP     {name}  [site spelling kept; sheet has {city!r}]")
        known = conts.get(k[1])
        if known and len(known) == 1 and cont not in known:
            site = next(iter(known))
            moved.setdefault((country, site, cont), []).append(name)
            cont = site
        out.append([name, country, cont])
    for (country, site, cont), cities in moved.items():
        print(f"  = KEEP     {country} in {site}  [sheet says {cont}, for {', '.join(cities)}]")
    return sorted(out, key=lambda r: (key(r[0]), key(r[1])))


def report(old, new):
    o = {(c, k): cont for c, k, cont in old}
    n = {(c, k): cont for c, k, cont in new}
    added, removed = [r for r in n if r not in o], [r for r in o if r not in n]
    print(f"Sheet: {len(new)} places | site currently: {len(old)} rows")
    for c, k in added:
        flag = "" if k in {x[1] for x in o} else "  [NEW COUNTRY: check the spelling]"
        print(f"  + ADD      {c} | {k} | {n[c, k]}{flag}")
    for r in n:
        if r in o and o[r] != n[r]:
            print(f"  ~ CHANGE   {r[0]}: {o[r]} -> {n[r]}")
    for c, k in removed:
        print(f"  - REMOVE   {c} ({k})  [on site, not in the sheet]")
    if old == new:
        print("  (no changes)")
    return old != new, bool(removed)


def write_atomic(content):
    # Temp file + rename, so an iCloud placeholder never has to download first.
    fd, tmp = tempfile.mkstemp(dir=REPO, prefix=".travel.", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.chmod(tmp, 0o644)
        os.replace(tmp, TRAVEL)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="saved Composio response for the Cities tab (JSON)")
    ap.add_argument("--write", action="store_true", help="write travel.md (default is a dry run)")
    ap.add_argument("--confirm-remove", action="store_true", help="allow --write to drop REMOVE rows")
    a = ap.parse_args()
    places = load_sheet(a.file)
    lines, start, end, old = parse_table(read_current())
    new = merge(places, old)
    changed, removals = report(old, new)
    if not changed:
        return
    if not a.write:
        print("Dry run: nothing written. Re-run with --write to apply.")
    elif removals and not a.confirm_remove:
        die("there are REMOVE lines. Confirm them with the user, then add --confirm-remove.")
    else:
        table = [f"| {' | '.join(r)} |" for r in new]
        write_atomic("\n".join(lines[:start + 2] + table + lines[end:]) + "\n")
        print(f"Wrote {TRAVEL}")


if __name__ == "__main__":
    main()
