#!/usr/bin/env python3
"""Find the sections of the monthly updates that discuss a project.

Usage:
  python3 gather_sources.py _posts/<post>.md [--terms "word,phrase,..."]
                            [--drafts] [--full] [--min-score N (default 2)]
                            [--only _updates/<file>.md]
  python3 gather_sources.py --title "Project title" [same options]

With --title there is no post yet (the new-project skill): the search terms are
the title's own words plus --terms, and --min-score defaults to 1. Run it from
the repo root.

Search terms come from the post's tags, title and Project Overview table
(generic words are dropped), the post's own slug (so updates that link to the
post match), the specific pages the post links to (e.g. its published report),
plus anything passed with --terms. Each update in
_updates/ (and _drafts/ with --drafts) is split into sections at its #/##/###
headings, and each section is scored by how many distinct terms it mentions.

Output, in date order: file, heading path, line range, score, matched terms,
and the image and Vimeo lines in that section (with whether each image file
exists). With --full, the section text is printed too. Reports only; never
edits. With --only, just that one update (or draft) file is searched, for
runs that fold a single newly published update into a post. Matching is crude: always read the hits and judge relevance yourself.
"""
import re
import sys
from pathlib import Path

GENERIC = {
    # Tags and title words that match far too much on their own.
    "ai", "llm", "llms", "model", "models", "data", "platform", "assistant",
    "agent", "agents", "machine", "learning", "ml", "neural", "network",
    "prediction", "forecasting", "policy", "government", "tool", "using",
    "with", "the", "and", "for", "from", "into", "of", "to", "a", "an", "in",
    "on", "by", "how", "what", "via", "new", "large", "language", "complete",
    "republic", "ministry", "office", "united", "nations", "national",
    "building", "deploying", "automating", "tracking", "mapping",
    "simulating", "monitoring", "promoting", "manage", "managing",
    "state", "owned", "enterprises", "that", "this", "uk", "un", "public", "health", "people", "world", "early", "action", "satellite",
}


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1), text[m.end():]) if m else ("", text)


def derive_terms(post_text):
    fm, body = front_matter(post_text)
    terms = set()
    in_tags = False
    for line in fm.splitlines():
        if re.match(r"^tags:", line):
            in_tags = True
            continue
        if in_tags:
            m = re.match(r"^\s+-\s+(.+)$", line)
            if m:
                terms.add(m.group(1).strip().strip('"').lower())
                continue
            if line.strip():
                in_tags = False
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', fm, re.M)
    words = []
    if title:
        words += re.findall(r"[A-Za-z][A-Za-z'-]+", title.group(1))
    # Proper nouns from the Client row (the Motivation row is too wordy to help).
    for row in re.findall(r"^\|\s*\*\*Client\*\*\s*\|(.*)\|", body, re.M):
        words += re.findall(r"[A-Za-z][A-Za-z'-]+", row)
    for w in words:
        if not w[0].isupper():
            continue
        lw = w.lower()
        if lw.endswith("'s"):
            lw = lw[:-2]
        if len(lw) > 3 or (w.isupper() and len(w) >= 2):
            terms.add(lw)
    acronyms = set(re.findall(r"\(([A-Z][A-Za-z]{1,7})s?\)", body))
    terms |= {a.lower() for a in acronyms}
    # Specific pages the post links to (a published report, a repo, a tool):
    # an update that links the same page is talking about the project, even
    # if it uses none of the post's words.
    for url in re.findall(r"\]\((https?://[^)\s]+)\)|^(https?://\S+)$", body, re.M):
        url = (url[0] or url[1]).split("#")[0].rstrip("/")
        if not re.search(r"wikipedia\.org|doi\.org|jess-rapson\.com/updates", url) and url.count("/") > 3:
            terms.add(url.lower().split("://", 1)[1])
    return {t for t in terms if t not in GENERIC and len(t) > 1}


def title_terms(title):
    """Search terms for a project that has no post yet: every distinctive word
    of its title, singular (the patterns match an optional trailing s), plus
    the -ies plural of words ending in y."""
    terms = set()
    for w in re.findall(r"[A-Za-z][A-Za-z'-]+", title):
        if len(w) <= 3 and not w.isupper():
            continue
        w = w.lower()
        if w.endswith("ies"):
            w = w[:-3] + "y"
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 4:
            w = w[:-1]
        if w in GENERIC or w + "s" in GENERIC:
            continue
        terms.add(w)
        if w.endswith("y"):
            terms.add(w[:-1] + "ies")
    return terms


def post_slug(post):
    """The slug part of the post's URL (filename minus the date), which an
    update linking to the post will contain."""
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", post.stem).lower()


def sections(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    out, stack, start, buf = [], [], 0, []

    def flush(end):
        if buf:
            out.append((" > ".join(h for _, h in stack) or "(top)", start + 1, end, list(buf)))

    in_style = False
    for i, line in enumerate(lines):
        if "<style>" in line:
            in_style = True
        if in_style:
            if "</style>" in line:
                in_style = False
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush(i)
            level = len(m.group(1))
            stack = [(l, h) for l, h in stack if l < level] + [(level, m.group(2).strip())]
            start, buf = i, [line]
        else:
            buf.append(line)
    flush(len(lines))
    return out


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    opts = {"--drafts": False, "--full": False}
    for k in list(opts):
        if k in args:
            opts[k] = True
            args.remove(k)
    extra, min_score, only, title = [], 2, None, None
    if "--title" in args:
        i = args.index("--title")
        title = args[i + 1]
        min_score = 1
        del args[i:i + 2]
    if "--only" in args:
        i = args.index("--only")
        only = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if "--terms" in args:
        i = args.index("--terms")
        extra = [t.strip().lower() for t in args[i + 1].split(",") if t.strip()]
        del args[i:i + 2]
    if "--min-score" in args:
        i = args.index("--min-score")
        min_score = int(args[i + 1])
        del args[i:i + 2]
    if title:
        repo = Path(".").resolve()
        if not (repo / "_updates").is_dir():
            sys.exit("--title: run this from the repo root")
        terms = title_terms(title) | set(extra)
    else:
        post = Path(args[0]).resolve()
        repo = post.parent.parent
        terms = derive_terms(post.read_text(encoding="utf-8")) | set(extra) | {post_slug(post)}
    print("Search terms:", ", ".join(sorted(terms)))
    print("(Re-run with --terms to add project nicknames, people, places or acronyms the updates use.)\n")

    files = sorted((repo / "_updates").glob("*.md"))
    if opts["--drafts"]:
        files += sorted((repo / "_drafts").glob("*.md"))
    if only:
        if not only.exists():
            sys.exit(f"--only: {only} does not exist")
        files = [only]
    patterns = {t: re.compile(r"(?<![A-Za-z])" + re.escape(t) + r"s?(?![A-Za-z])", re.I) for t in terms}
    hits = 0
    for f in files:
        for heading, a, b, buf in sections(f):
            text = "\n".join(buf)
            matched = sorted(t for t, p in patterns.items() if p.search(text))
            if len(matched) < min_score:
                continue
            hits += 1
            print(f"== {f.relative_to(repo)}  lines {a}-{b}  score {len(matched)}")
            print(f"   heading: {heading}")
            print(f"   matched: {', '.join(matched)}")
            for line in buf:
                im = re.search(r"\{\{\s*'(/assets/images/[^']+)'", line)
                if im:
                    exists = (repo / im.group(1).lstrip("/")).exists()
                    print(f"   image:  {im.group(1)}{'' if exists else '  (MISSING)'}")
                vm = re.search(r"player\.vimeo\.com/video/(\d+)", line)
                if vm:
                    print(f"   vimeo:  {vm.group(1)}")
            if opts["--full"]:
                print("\n" + text.strip() + "\n")
            print()
    if not hits:
        print("No matching sections. Try --terms with other names for the project, or --drafts.")


if __name__ == "__main__":
    main()
