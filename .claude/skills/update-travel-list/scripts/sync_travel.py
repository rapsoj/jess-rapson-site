#!/usr/bin/env python3
"""Find places in the monthly updates and add them to the table in travel.md.

Usage:
  sync_travel.py --scan [--since YYYY-MM]   # passages that may name a new place
  sync_travel.py --add FILE                 # "City | Country | Continent" lines ("-" = stdin)
  sync_travel.py --add FILE --write         # write travel.md (default: dry run)

--scan only reads, and only lists candidates: Claude decides which are places Jess
went to. --add only ever adds rows. It never removes, renames or edits one. On any
doubt (bad line, unknown continent, country spelled or placed differently from the
table) it exits non-zero and writes nothing.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
TRAVEL = REPO / "travel.md"
HEADER = "| City | Country | Continent |"
TABLE_END = "{: .reading-table}"
CONTINENTS = {"Africa", "Antarctica", "Asia", "Europe", "North America", "Oceania", "South America"}
TRAVEL_WORDS = re.compile(
    r"\b(travel\w*|trips?|flew|flights?|flying|drove|visit\w*|went to|weekend|holiday|stopp?ed (?:in|at)|"
    r"hik\w+|day out|trains?|explor\w+|stay\w* in|div(?:e|ed|es|ing)|dove|camp\w*|conference|summit|"
    r"swim\w*|swam|beach|cav(?:e|es|ing)|tour\w*|back (?:in|to|from))\b", re.I)
NAME = re.compile(r"[^\W\d_a-z][\w'’-]*(?:[ -](?:(?:de|la|le|of|the|on|upon|in|ob|der|sur)[ -])*[^\W\d_a-z][\w'’-]*)*")


def die(msg):
    sys.exit(f"ABORT: {msg}\nNothing was written.")


def key(s):
    """Compare and sort ignoring accents and case: Córdoba = cordoba."""
    s = unicodedata.normalize("NFD", s.replace("’", "'"))
    return "".join(c for c in s if not unicodedata.combining(c)).casefold().strip()


def read_current():
    """Read travel.md, falling back to git HEAD if it's an iCloud placeholder."""
    flags = subprocess.run(["ls", "-lO", str(TRAVEL)], capture_output=True, text=True).stdout
    if "dataless" in flags:
        print("note: travel.md is an iCloud placeholder; using the git HEAD copy as the base", file=sys.stderr)
        return subprocess.run(["git", "-C", str(REPO), "show", "HEAD:travel.md"],
                              capture_output=True, text=True, check=True, timeout=60).stdout
    return TRAVEL.read_text(encoding="utf-8")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_table(text):
    lines = text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == HEADER)
        end = next(i for i, l in enumerate(lines) if i > start and l.strip() == TABLE_END)
    except StopIteration:
        die(f"could not find the travel table ({HEADER} ... {TABLE_END}) in travel.md")
    rows = [cells(l) for l in lines[start + 2:end]]
    bad = [r for r in rows if len(r) != 3 or not all(r)]
    if bad:
        die(f"travel.md has rows without exactly three filled cells: {bad}")
    return lines, start, end, rows


def scan(since):
    rows = parse_table(read_current())[3]
    known = {key(c) for r in rows for c in r}
    files = [f for f in sorted((REPO / "_updates").glob("*.md")) if f.name[:7] >= since]
    if not files:
        die(f"no updates found in _updates/ from {since or 'the start'}")
    for f in files:
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"\A---\n.*?\n---\n|<style>.*?</style>", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
        print(f"== {f.name}")
        for n, line in enumerate(text.splitlines(), 1):
            if "assets/images" in line or not TRAVEL_WORDS.search(line):
                continue
            line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line).strip()
            # Sentence by sentence, so one long paragraph doesn't bury the place name.
            for s in re.split(r"(?<=[.!?])\s+", line):
                names = [m[0] for m in NAME.finditer(s) if m.start() > 0 and len(m[0]) > 2]
                if TRAVEL_WORDS.search(s) and any(key(x) not in known for x in names):
                    print(f"  L{n}: {s[:400]}")


def add(source, write):
    text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    lines, start, end, rows = parse_table(read_current())
    have = {(key(c), key(k)) for c, k, _ in rows}
    countries = {key(k): k for _, k, _ in rows}
    homes = {}
    for _, k, cont in rows:
        homes.setdefault(key(k), set()).add(cont)
    new, asked = [], 0
    for line in text.splitlines():
        if not line.strip():
            continue
        asked += 1
        row = [unicodedata.normalize("NFC", c) for c in cells(line)]
        if len(row) != 3 or not all(row):
            die(f"expected 'City | Country | Continent', got: {line!r}")
        city, country, cont = row
        if cont not in CONTINENTS:
            die(f"{city}: unknown continent {cont!r} (use one of {', '.join(sorted(CONTINENTS))})")
        known = countries.get(key(country))
        if known and known != country:
            die(f"{city}: the table spells this country {known!r}, not {country!r}")
        if known and cont not in homes[key(country)]:
            die(f"{city}: the table puts {country} in {' / '.join(sorted(homes[key(country)]))}, not {cont}")
        if (key(city), key(country)) in have:
            print(f"  = HAVE  {city} ({country})")
            continue
        same = [r for r in rows if key(r[0]) == key(city)]
        note = f"  [same name as the one in {same[0][1]}]" if same else ""
        note += "" if known else "  [NEW COUNTRY: check the spelling]"
        print(f"  + ADD   {city} | {country} | {cont}{note}")
        have.add((key(city), key(country)))
        new.append(row)
    if not asked:
        die("no places given.")
    print(f"travel.md: {len(rows)} rows, {len(new)} to add")
    if not new:
        return
    if not write:
        print("Dry run: nothing written. Re-run with --write to apply.")
        return
    table = [f"| {' | '.join(r)} |" for r in sorted(rows + new, key=lambda r: (key(r[0]), key(r[1])))]
    out = "\n".join(lines[:start + 2] + table + lines[end:]) + "\n"
    # Temp file + rename, so an iCloud placeholder never has to download first.
    fd, tmp = tempfile.mkstemp(dir=REPO, prefix=".travel.", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(out)
        os.chmod(tmp, 0o644)
        os.replace(tmp, TRAVEL)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"Wrote {TRAVEL}")


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--scan", action="store_true", help="list passages that may name a new place")
    mode.add_argument("--add", metavar="FILE", help='places to add ("-" for stdin)')
    ap.add_argument("--since", default="", metavar="YYYY-MM", help="with --scan: skip earlier updates")
    ap.add_argument("--write", action="store_true", help="with --add: write travel.md")
    a = ap.parse_args()
    if a.since and not re.fullmatch(r"\d{4}-\d{2}", a.since):
        die("--since must be YYYY-MM")
    scan(a.since) if a.scan else add(a.add, a.write)


if __name__ == "__main__":
    main()
