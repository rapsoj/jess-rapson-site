#!/usr/bin/env python3
"""Mechanical checks for a project post in _posts/.

Usage: python3 check_post.py _posts/<post>.md

Reports ERROR / WARN / INFO lines; never edits. Checks the filename, front
matter (title, banner image exists, last_modified_at, future date), the
.responsive-video <style> block, balanced Liquid braces and HTML tags, image
lines (format, file exists with exactly this case, committed to git under exactly this path, caption on the next line), Vimeo embeds, links to
earlier updates and posts, American spellings, and leftover placeholders.
"""
import datetime
import os
import re
import subprocess
import unicodedata
import sys
from pathlib import Path

# Common American spellings. Hits are WARNs: check each by hand, because proper
# nouns, official names, quotes and titles keep their own spelling, and
# "program" is correct for software.
AMERICAN = re.compile(
    r"\b\w*[a-z]iz(e|ed|es|ing|ation|ations)\b"
    r"|\b(behavi|col|fav|flav|hon|hum|lab|neighb|rum|harb|endeav|arm|vap|cand)ors?\b"
    r"|\b(behavi|col|fav|flav|hon|hum|lab|neighb)or(ed|ing|ful|ite|able|s)\b"
    r"|\b(cent|theat|met|fib|lit|sab)ers?\b"
    r"|\b(travel|model|label|cancel|fuel|signal|channel|level|total|dial|marvel|counsel|tunnel|equal)(ed|ing|er|ers)\b"
    r"|\bprograms?\b|\bgray\b|\w*analyz\w*|\bcatalog\b|\blicense\b|\bdefense\b|\boffense\b"
    r"|\bmom\b|\w*skeptic\w*|\baging\b|\bjudgment\b|\baluminum\b|\bfall (term|semester)\b",
    re.I,
)
# Words that match the pattern but are fine in British English.
BRITISH_OK = {"size", "sized", "sizes", "seize", "seized", "prize", "prizes", "capsize", "baptize"}


def tracked_files(repo):
    """Paths git tracks or has staged, exactly as git stores them (case-sensitive)."""
    try:
        out = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "assets"],
                             capture_output=True, check=True).stdout
        return {unicodedata.normalize("NFC", x) for x in out.decode("utf-8").split("\0") if x}
    except Exception:
        return None


def exact_exists(repo, rel):
    """Case-sensitive existence check. macOS ignores case, GitHub Pages doesn't."""
    cur = repo
    for part in Path(rel).parts:
        try:
            names = {unicodedata.normalize("NFC", n) for n in os.listdir(cur)}
        except OSError:
            return False
        if unicodedata.normalize("NFC", part) not in names:
            return False
        cur = cur / part
    return True


def image_problem(repo, url, tracked):
    """Return an error string for an /assets/... image path, or None if it is fine."""
    rel = unicodedata.normalize("NFC", url.lstrip("/"))
    f = repo / rel
    if not f.exists():
        return f"image {url} does not exist"
    if not exact_exists(repo, rel):
        real = next((n for n in os.listdir(f.parent) if n.lower() == f.name.lower()), "?")
        return f"image {url} has the wrong case: the file on disk is '{real}' (GitHub Pages is case-sensitive)"
    if tracked is not None and rel not in tracked:
        other = next((t for t in tracked if t.lower() == rel.lower()), None)
        if other:
            return (f"git tracks this image as '{other}', not '{rel}' (case differs, so it 404s on the live site). "
                    f"Fix with: git mv -f '{other}' '{rel}'")
        return f"image {url} is not committed to git: stage it with the post (git add '{rel}') or it will 404 on the live site"
    return None


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    post = Path(sys.argv[1]).resolve()
    repo = post.parent.parent
    text = post.read_text(encoding="utf-8")
    lines = text.splitlines()
    errors = 0
    tracked = tracked_files(repo)

    def p(level, n, msg):
        nonlocal errors
        if level == "ERROR":
            errors += 1
        loc = f"line {n}: " if n else ""
        print(f"{level:5} {loc}{msg}")

    # Filename and date.
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})-[a-z0-9-]+\.md$", post.name)
    if not m:
        p("ERROR", None, f"filename {post.name} is not YYYY-MM-DD-slug.md")
    else:
        d = datetime.date(*map(int, m.groups()))
        if d > datetime.date.today():
            cfg = (repo / "_config.yml").read_text(encoding="utf-8")
            if not re.search(r"^future:\s*true", cfg, re.M):
                p("WARN", None, f"post date {d} is in the future and _config.yml has no `future: true`, "
                  "so Jekyll will not publish it. Ask the user whether the date is intended.")

    # Front matter.
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not fm:
        p("ERROR", 1, "no front matter")
        fm_text = ""
    else:
        fm_text = fm.group(1)
    for key in ("title", "image", "categories", "tags", "last_modified_at"):
        if not re.search(rf"^{key}:", fm_text, re.M):
            p("ERROR" if key in ("title", "image") else "WARN", None, f"front matter has no `{key}`")
    for key in ("path", "thumbnail"):
        im = re.search(rf"^[ \t]+{key}:[ \t]*(\S*)", fm_text, re.M)
        if im and not im.group(1):
            p("ERROR", None, f"banner image.{key} is blank: waiting for the user's hero image, so don't publish yet")
        elif im:
            f = repo / im.group(1).lstrip("/")
            if not f.exists():
                near = [c.name for c in f.parent.glob("*") if c.stem[:6].lower() == f.stem[:6].lower()] if f.parent.exists() else []
                hint = f" (did you mean {', '.join(near)}?)" if near else ""
                p("ERROR", None, f"banner image.{key} {im.group(1)} does not exist{hint}")
            else:
                prob = image_problem(repo, im.group(1), tracked)
                if prob:
                    p("ERROR", None, f"banner image.{key}: {prob}")
    lm = re.search(r"^last_modified_at:\s*(\S+)", fm_text, re.M)
    today = datetime.date.today().isoformat()
    if not lm:
        p("ERROR", None, f"front matter has no last_modified_at; add `last_modified_at: {today}`")
    elif lm.group(1) != today:
        p("ERROR", None, f"last_modified_at is {lm.group(1)}; set it to today ({today}) because the post has been rewritten")

    # Style block.
    n_style = text.count("<style>")
    if n_style > 1:
        p("ERROR", None, f"{n_style} <style> blocks; keep exactly one")
    has_video = "player.vimeo.com" in text
    if has_video and n_style == 0:
        p("ERROR", None, "Vimeo embed but no .responsive-video <style> block")

    # Liquid and HTML balance.
    if text.count("{{") != text.count("}}"):
        p("ERROR", None, "unbalanced {{ }} (liquid.error_mode is strict: the build will fail)")
    if text.count("{%") != text.count("%}"):
        p("ERROR", None, "unbalanced {% %}")
    for tag in ("div", "iframe", "style"):
        o = len(re.findall(rf"<{tag}\b", text))
        c = len(re.findall(rf"</{tag}>", text))
        if o != c:
            p("ERROR", None, f"<{tag}> opened {o} times, closed {c} times")

    # Body checks.
    body_start = fm.end() if fm else 0
    start_line = text[:body_start].count("\n")
    if "# Project Overview" not in text:
        p("WARN", None, "no `# Project Overview` table")
    for i, line in enumerate(lines[start_line:], start=start_line + 1):
        if "![" in line:
            im = re.match(r"^!\[no-alignment\]\(\{\{ '(/assets/images/[^']+)' \| absolute_url \}\}\)\s*$", line)
            if not im and re.match(r"^!\[[^\]]*\]\(https?://[^)]+\)\s*$", line):
                p("WARN", i, "external image (e.g. a GIF reused from an update): fine if the update used it too, but it can break if the host removes it")
            elif not im:
                p("ERROR", i, "image line is not in the form ![no-alignment]({{ '/assets/images/...' | absolute_url }})")
            else:
                prob = image_problem(repo, im.group(1), tracked)
                if prob:
                    p("ERROR", i, prob)
            nxt = lines[i] if i < len(lines) else ""
            if nxt.strip() == "" and i + 1 < len(lines) and re.match(r"^\*.+\*\s*$", lines[i + 1]):
                p("WARN", i, "blank line between image and caption (house style puts the caption on the very next line)")
            elif not re.match(r"^\*.+\*\s*$", nxt):
                p("WARN", i, "image has no italic caption on the next line")
        for src in re.findall(r"<img[^>]+src=\"\{\{ '(/assets/[^']+)'", line):
            prob = image_problem(repo, src, tracked)
            if prob:
                p("ERROR", i, prob)
        for url in re.findall(r"https://jess-rapson\.com/updates/([0-9a-z-]+)/?", line):
            if not (repo / "_updates" / f"{url}.md").exists():
                p("ERROR", i, f"link to update {url} but _updates/{url}.md does not exist")
        if re.search(r"\]\s+\(", line):
            p("WARN", i, "space between ] and ( breaks the link")
        if re.search(r"\]\((?!https?://|/|#|mailto:)[^)]*\)", line) and "![" not in line:
            p("WARN", i, "link target does not look like a URL")
        if re.search(r"\bTODO\b|\bTBD\b|XXX|\?\?\?|lorem ipsum", line, re.I) and not line.lstrip().startswith("|"):
            p("WARN", i, "leftover placeholder")
        prose = re.sub(r"\]\([^)]*\)|\{\{.*?\}\}|https?://\S+|<[^>]+>", " ", line)
        for m in AMERICAN.finditer(prose):
            if m.group(0).lower() not in BRITISH_OK:
                p("WARN", i, f"American spelling? '{m.group(0)}' (use British English unless it's a proper noun, quote, title or 'program' for software)")
        if re.match(r"^\s*([-*+]|\d+[.)])\s+(\*\*|__)", line):
            p("ERROR", i, "list item starts with bold text (reads as AI-generated): rewrite as prose, or as a plain list with no bold lead-in")
        if re.match(r"^\s*[-*] ", line) and not re.match(r"^\s*\*[^*]+\*\s*$", line):
            p("INFO", i, "bullet point: make sure it's a real list, not leftover notes")

    words = len(re.findall(r"[A-Za-z']+", re.sub(r"<style>.*?</style>", "", text[body_start:], flags=re.S)))
    p("INFO", None, f"{words} words in the body")
    print(f"\n{errors} error(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
