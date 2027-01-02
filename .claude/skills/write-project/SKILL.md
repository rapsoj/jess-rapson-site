---
name: write-project
description: Write up a stub project post in _posts/ (one that has only front matter, a one-line summary and the Project Overview table) into a full project write-up, using what Jess wrote about the project across the monthly updates in _updates/ and reusing their images. Modelled on the Tracking Conflict Displacement post. It covers the problem, what was tried, what worked, what was built, results, impact and lessons, tied to wider lessons about algorithmic governance. When the run is done, commits and pushes to the updates branch, which auto-merges into master (the live/main branch) and deploys. Use when the user asks to write, fill in, flesh out, finish or expand a project post or project page, or names a project that only has an overview.
---

# Write up a project post from the monthly updates

Read `STATE.md` first if it isn't already in context. Watch out for iCloud placeholders: run `ls -lO` on a file before reading it. If it shows `dataless`, ask the user to **Download Now** in Finder instead of waiting on the read. Scripts live in `.claude/skills/write-project/scripts/`. Run them from the repo root. They only report and never edit.

**The golden rule: every fact in the post must come from the updates (or the post's own existing text, or the user).** You are turning Jess's monthly notes into one coherent story. You are not researching or inventing the project. When the updates don't say something (results, numbers, what happened at handover), leave it out and ask. Don't fill the gap with plausible detail.

## 1. Pick the post

```bash
python3 .claude/skills/write-project/scripts/find_stubs.py
```

- If the user named a project, use that post (match on title or slug). If it has no post at all, use the **`new-project`** skill instead.
- Otherwise, list the `STUB` posts and ask which one. Posts older than mid-2024 (before `_updates/` begins in May 2024) usually have no update coverage. Say so when you list them.
- Save an untouched copy: `cp _posts/<file> <scratchpad>/<file>.orig`.
- Check the branch is `updates` (`cat .git/HEAD`, because `git status` can hang on iCloud).

## 2. Gather everything the updates say about it

```bash
python3 .claude/skills/write-project/scripts/gather_sources.py _posts/<file>.md --drafts
```

The script turns the post's tags, title, client and acronyms into search terms. It scores every `#`/`##` section of every update (and draft, with `--drafts`) and lists the matching sections with their images and Vimeo IDs.

- **Look for indirect mentions, not just keywords.** The script also matches the post's own URL slug (an update linking to the post) and the specific pages the post links to (e.g. its published report), because updates often refer to a project only that way ("my G7 policy paper", a link to the report). Also check for **companion projects**: when an update discusses this project alongside another (two policy briefs written together, a tool built for one client and reused for another), read the whole passage, because it usually covers both.
- **Widen the net.** Updates often call a project something other than its post title: a nickname (*TentNetFA*, *BioScanCast*), a place, a partner organisation, a collaborator's name, or "AGF project". Rerun with `--terms "a,b,c"` using names you spot in the first hits, and try `--min-score 1` if coverage looks thin.
- **Read each relevant update section in full** (`--full`, or Read the file at the line range), including the surrounding sections. Projects often get a passing mention under "Old Projects", "Things Ongoing", "Wrapping Up" or similar. Also look at the next update after the last hit, in case the project is mentioned there without the key terms.
- **Drafts in `_drafts/` are unpublished, rough notes.** Use them only as hints. Don't put facts that appear only in a draft into the post (it gets pushed live). List them in the report instead.
- Read the post's own front matter and Project Overview table too. Its **Outcome** and **Status** rows say how the story ends, and the post has to agree with them.
- Read `_posts/2026-03-22-tracking-conflict-displacement.md` in full before writing (unless it's already in context). It is the reference for structure, length, voice and image handling.

Then build a **source map** in the scratchpad: a chronological list of what each update says (date, update URL, key facts and quotes, images with their captions, Vimeo IDs). Every paragraph you write later should trace back to a line in this map.

**Check coverage against the arc in step 3.** If whole stages are missing (typically *what worked*, *results* or *impact*), don't invent them. By default, write only the parts the updates support (a shorter post is fine), and list the missing stages in the final report. For example: "the updates only describe the kickoff (June 2026); there's nothing on what was built, how it was tested or how the handover went". That way the user can send notes for a follow-up edit. If the user gave notes in the request, use them. Don't paper over the gap.

## 3. Plan the story

The reference post follows this arc. Use the same shape, but let the material decide the exact headings (the reference uses *The Problem*, *Working with the Data*, *Results*, *Impact*):

1. **Opening, before any heading, straight after the overview table**: 2–5 short paragraphs on how the project came about. Who got in touch, or how Jess found it (an email, a conference, a cold pitch), and why she cared. This is personal and conversational, and it links back to the update where it started.
2. **`# The Problem`**: what goes wrong in the world without this, and for whom, at what scale. Give the concrete context (numbers, institutions, constraints) and explain why the status quo (manual work, under-resourced departments, missing data) can't cope. End on why an algorithmic approach makes sense here.
3. **`# <What was tried / built>`** (e.g. *Working with the Data*, *Building the Assistant*, *Designing the Model*): the honest journey. Cover the first approaches and why they fell short, dead ends that were abandoned (and why), pivots, and the insight that made it work (often domain knowledge or a better workflow, not a cleverer model). Explain the final design in plain language, with a technical aside for those who want it. This is usually the longest section, and the best place for images.
4. **`# Results`**: how well it works, measured the way the *end users* care about, not just a headline metric. Include spot checks, demos or embedded videos, and be candid about limitations and where it fails.
5. **`# Impact`**: what happened next. Handover, adoption, who uses it now, funding and follow-on work, open-source links. Must match the overview table's **Outcome**.
6. **Lessons and the wider picture** (its own section, e.g. `# Lessons`, or woven into Impact if short). See below.

Not every project needs every section. A policy brief or a short project can collapse stages 3–4. Don't pad.

### Lessons and algorithmic governance (the bonus points)

The site's through-line is **government by algorithm**: when and how algorithms should inform or make public decisions, and what it takes for them to actually be used. Close by drawing out what this project teaches about that, **grounded in what Jess herself wrote in the updates**. She often states the lesson outright, as in "the challenge here is not really technical; it is finding the right workflow", "tool hell", "understand exactly what the end users actually care about", or "how far you can get by having an idea and sending an email". Themes worth looking for:

- the gap between a technically impressive tool and one that changes decisions (adoption, workflow fit, handover, maintenance and technical debt)
- measuring success by the decision-maker's needs, and comparing against the next-best (human) alternative
- domain knowledge beating domain-neutral engineering
- data quality and the human labour behind "automated" systems
- accountability, legitimacy and evidence standards when algorithms inform public or legal decisions
- capacity: algorithms as a way for under-resourced institutions to do what they otherwise can't

Pick the one to three that the material actually supports, and say them in Jess's voice, as prose paragraphs (never a bulleted list with bold lead-ins). Earlier updates or posts that make the same point can be linked (full URL). Don't moralise or tack on generic AI-ethics paragraphs.

## 4. Write it

Edit the post in place. Keep the front matter, the summary sentence, the `<style>` block and the Project Overview table, then write the new content after the table.

**Front matter and housekeeping**
- **Always set `last_modified_at` in the front matter to today's date** (`YYYY-MM-DD`), adding the field if it's missing. The site shows it as the post's update date, and `check_post.py` reports an ERROR until it matches today.
- Fix a broken banner path if `check_post.py` flags one (e.g. a typo in `image.path`/`thumbnail` where the intended file clearly exists).
- Don't change the title, categories, tags or credit unless they are clearly wrong. If so, ask.
- If the filename date is in the future, Jekyll won't publish the post (no `future: true` in `_config.yml`). Don't rename it, because the date is part of the post's URL. Flag it in the final report so the user can decide.
- Fix obvious typos in the summary sentence and overview table (e.g. "by by").

**Voice**: write it so it reads like Jess wrote it, because she did, in the updates. Use first person ("I", "we", "my collaborator, [Name](link)"), conversational and candid, with dry humour, asides in parentheses and the occasional "yikes". Be honest about what didn't work. **Reuse her own sentences and phrasing from the updates where they work**, smoothing tense ("I will be hiring" → "I hired") only when a later update confirms that it happened. Don't promote plans into facts.

**No bold lead-ins, ever.** Never write a bullet or numbered list whose items start with bold text (`- **Domain knowledge wins.** ...`, `1. **Temporal**: ...`). It reads as AI-generated. Lessons, stages of a model and lists of findings are written as ordinary paragraphs, with a short topic sentence doing the work the bold text would have done. A plain list (no bold) is fine only for things that really are lists, such as a set of recommendations quoted from a report. `check_post.py` reports bold-led list items as an ERROR.

**British English, always.** Everything you write in the post (prose, captions, headings, the summary sentence and the overview table) uses British spelling and usage. This applies to sentences reused from the updates as well, since they occasionally slip.
- *-ise/-isation* (synthesise, organise, prioritise, optimise, organisation), *-our* (behaviour, colour, favourite, labour, neighbour), *-re* (centre, metre, theatre), doubled *l* (modelling, labelled, travelled, cancelled), *-ce* nouns (licence, defence, practice / practise as the verb), *analyse*, *catalogue*, *grey*, *programme* (but computer *program*), *sceptical*, *ageing*, *judgement*, *towards*, *autumn* rather than *fall*, *mum*.
- Use British usage too: "in hospital", "at the weekend", "maths", "whilst" or "while" (both fine), and dates written as "3 October 2026".
- Leave proper nouns, official names, titles of works, direct quotes and URLs exactly as they are (*World Health Organization*, *Center for AI Safety*).
- `check_post.py` flags likely American spellings as WARNs. Fix every hit that isn't a proper noun, quote, title or software *program*, and also read through for anything the pattern misses.

**Explain for a curious non-specialist**: spell out acronyms on first use, gloss or link technical terms (Wikipedia or official sites, links you have checked), and link to the update where each part of the story was first told (`https://jess-rapson.com/updates/YYYY-MM-DD-month/`). Follow step 4 of the `review-update` skill (`.claude/skills/review-update/SKILL.md`) for grammar and jargon.

**Images**: use the update images from your source map wherever they illustrate the story. Point at them where they already live, and don't copy them:
```
![no-alignment]({{ '/assets/images/updates/2025/06-june/tents.png' | absolute_url }})
*Caption in italics on the very next line.*
```
- **Image paths are case-sensitive on the live site** (GitHub Pages), although macOS isn't. Copy each path exactly as git tracks it (`git ls-files assets/images/... | grep -i <name>`), including the extension case (`.JPG` ≠ `.jpg`). `check_post.py` reports an ERROR when a path's case doesn't match the file on disk, when git tracks the file under a different case (fix it with the `git mv -f` it suggests, which also fixes other pages that use the file), or when the image isn't committed. A new or renamed image has to be staged with the post.
- Captions render underneath their image because of the `.entry-content p > img { display: block; }` rule at the end of `assets/stylesheets/main.css`. Keep the caption on the line straight after the image, with no blank line in between.
- Rewrite each caption to fit its new place in the story, in the same dry voice, without claiming anything about the picture that the update didn't say. View the image with Read if you need to (after checking it isn't `dataless`).
- Project-specific images the user supplies go in `assets/images/projects/<slug>/`.
- Vimeo embeds from the updates can be reused with the standard `<div class="responsive-video">` block (the post's `<style>` block already supports it).
- Place images where the text discusses them, roughly one every few paragraphs in the technical section. Don't stack them all at the end.

**Length**: as long as the material supports. The reference post is about 3,000 words because the updates covered the project over many months. A project with one update's worth of material should be a few hundred words, not stretched.

## 5. Check

```bash
python3 .claude/skills/write-project/scripts/check_post.py _posts/<file>.md
```

Fix every ERROR. Fix WARNs unless there's a good reason not to, and mention the reason. That includes every American-spelling WARN, unless the word is a proper noun, quote, title or software *program*. Then reread the post against your source map. **For each paragraph, confirm the facts appear in an update** (or came from the user). Delete anything that doesn't, and list it in the report.

## 6. Commit and push (publishes to the live site)

Once step 5 passes with **no ERRORs**, commit and push straight away. Don't wait for confirmation, because the user has asked for every run to end with a push. If ERRORs remain that you can't fix, don't push: report them instead.

The live (main) branch is **`master`**, but it is updated **through `updates`**. Pushing to `updates` triggers `.github/workflows/auto-merge.yml`, which merges `updates` into `master` and deploys to GitHub Pages. A direct push to `master` would not deploy and would make the branches diverge, so **never push to `master` directly**. "Push to main" means this pipeline.

```bash
cat .git/HEAD                       # must be refs/heads/updates; if not, stop and tell the user
git add _posts/<file>.md            # plus assets/images/projects/<slug>* if any were added or renamed
git commit -m "Write up <project> project post"
git push origin updates
```

- Stage this post, its own images, and any changes to this skill. Don't stage `_drafts/`, unpublished draft images, or other unrelated changes unless the user asks.
- If the push is rejected because the remote is ahead, run `git pull --rebase origin updates` and push again. If there's a conflict, stop and tell the user.
- Optionally confirm the deploy with `gh run list -R rapsoj/jess-rapson-site --workflow auto-merge.yml --limit 1` if `gh` is available. The Action takes a minute or two.

## 7. Report

Tell the user:
1. **What was published**: the commit hash and the live URL. `_config.yml` sets no `permalink` for posts, so Jekyll's default (categories plus date plus slug) applies. Work the URL out from an existing post's link on https://jess-rapson.com/posts/ rather than guessing.
2. **Sources used**: the updates (and drafts) drawn on, and the images reused.
3. **The post outline**: the headings with a one-line summary of each, plus the closing lesson(s).
4. **Spelling**: confirmation that the post is in British English, and any American spellings deliberately kept (proper nouns, quotes) and why.
5. **Gaps and open questions**: stages the updates didn't cover, facts left out, anything taken from drafts, housekeeping (future date, banner path, a "TBD" Outcome), and the terms you linked or glossed. Offer to fold in any notes as a follow-up edit, which also ends with a push.
