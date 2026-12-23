#!/usr/bin/env python3
"""List the project posts in _posts/ that one update seems to mention.

Usage:
  python3 projects_in_update.py _updates/<file>.md [--min-score N (default 2)]

For every post, search terms are derived exactly as gather_sources.py does
(tags, title, client, acronyms, the post's slug and the pages it links to), and each #/##/### section of the update is
scored by how many distinct terms it mentions. Posts with at least one section
at or above --min-score are listed with the matching headings and terms,
strongest first. Reports only; never edits. Matching is crude: read the
listed sections, and the whole update, before deciding a project is really
discussed (and look for nicknames the terms miss).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gather_sources import derive_terms, post_slug, sections  # noqa: E402


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    min_score = 2
    if "--min-score" in args:
        i = args.index("--min-score")
        min_score = int(args[i + 1])
        del args[i:i + 2]
    update = Path(args[0]).resolve()
    repo = update.parent.parent
    secs = sections(update)
    results = []
    for post in sorted((repo / "_posts").glob("*.md")):
        terms = derive_terms(post.read_text(encoding="utf-8")) | {post_slug(post)}
        pats = {t: re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"s?(?![A-Za-z])", re.I) for t in terms}
        hits = []
        for heading, a, b, buf in secs:
            text = "\n".join(buf)
            matched = sorted(t for t, p in pats.items() if p.search(text))
            if len(matched) >= min_score:
                hits.append((len(matched), heading, a, b, matched))
        if hits:
            results.append((max(h[0] for h in hits), post, hits))
    if not results:
        print("No project posts matched. Check the update by eye for project nicknames.")
        return
    for best, post, hits in sorted(results, key=lambda r: -r[0]):
        print(f"== {post.relative_to(repo)}  best score {best}")
        for score, heading, a, b, matched in sorted(hits, key=lambda h: -h[0]):
            print(f"   lines {a}-{b}  score {score}  {heading}")
            print(f"      matched: {', '.join(matched)}")
        print()


if __name__ == "__main__":
    main()
