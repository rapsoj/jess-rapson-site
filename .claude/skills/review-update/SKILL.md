---
name: review-update
description: Review a monthly update draft in _drafts/ and publish it. Moves it into _updates/, fixes image paths, formatting and Markdown/Liquid syntax, copy-edits spelling (British English), grammar and flow while keeping Jess's voice, makes sure technical terms are explained or linked, then checks which existing project posts the update discusses and runs update-project on each, using only that update. Finally it commits and pushes the update and the project posts together, automatically, so the live site updates. It stops only to ask about open questions. Use when the user asks to review, proofread, finish, publish or post an update or draft, or names a month's update.
---

# Review and publish a monthly update

Read `STATE.md` first if it isn't already in context. The conventions below come from the published updates in `_updates/` (the June 2026 one is a clean reference). Watch out for iCloud placeholders: run `ls -lO` on a file before reading it, and if it shows `dataless`, ask the user to **Download Now** in Finder instead of waiting on the read.

## 1. Pick the draft

- List `_drafts/*.md`. If there's exactly one, use it. If there are several and the user didn't name one, ask which.
- Save an untouched copy to the scratchpad (`cp _drafts/<file> <scratchpad>/<file>.orig`) so you can show a diff later.
- Check the branch is `updates` (`cat .git/HEAD`; `git status` can hang on iCloud). If it isn't, stop and ask.

## 2. Move it into `_updates/`

- Target name: `_updates/YYYY-MM-DD-<month>.md`, where the date is the **last day of the update's month** and `<month>` is the lowercase month name (e.g. `2026-07-31-july.md`). Fix the draft's filename if it's wrong.
- If the target already exists **and is tracked with different content**, show the user the difference and ask before overwriting. (A tracked file that shows as deleted in `git status` is just the earlier copy that was moved back to drafts, so overwriting that is fine.)
- `mv` the file (drafts are untracked, so `git mv` won't work). Do all the following edits on the moved file.
- Front matter must be exactly:
  ```yaml
  ---
  title: "YYYY Month"
  last_modified_at: <today, YYYY-MM-DD>
  ---
  ```
  Set `last_modified_at` to today's date.

## 3. Run the mechanical checks

```bash
python3 .claude/skills/review-update/scripts/check_update.py _updates/<file>.md
```

The script only reports; it never edits. It checks the filename and front matter, the opening quote, the `<style>` block, balanced HTML tags and Liquid braces (`liquid.error_mode: strict` means bad Liquid fails the build), image lines and captions, whether each image file exists (it suggests the likely file for typos and case mismatches), image size, Vimeo embeds, links to earlier updates, leftover bullets and placeholders, and images in the folder that the post doesn't use. Fix every ERROR. Fix WARNs unless there's a good reason not to, and mention that reason. Run it again until no ERRORs are left.

### Image paths
- Every image uses exactly this form, with the caption on the next line:
  ```
  ![no-alignment]({{ '/assets/images/updates/YYYY/<month>/name.png' | absolute_url }})
  *Caption in italics.*
  ```
- Paths are case-sensitive on GitHub Pages (`photo.JPG` ≠ `photo.jpg`), even though macOS isn't. Match the real filename exactly. Correct typos such as `weird.pngp` → `weird.png` when the intended file is clear.
- If a referenced image doesn't exist and there's no obvious match, **ask**. Don't delete the line or guess.
- An **empty caption** (`**`): write a short caption only if the surrounding text makes the picture obvious, in the same dry, wry voice as the other captions. Otherwise ask the user for one, or offer to remove the line. Don't invent facts about what's in a photo you can't see. (You can view the image with Read to help, if it isn't a dataless placeholder.)
- **Unused images** in the folder: list them for the user. Don't delete them.
- **Large and HDR images**: fix them automatically, without asking, before running the final checks:
  ```bash
  .claude/skills/review-update/scripts/shrink_images.sh assets/images/updates/<year>/<month> <scratchpad>/<month>-originals
  ```
  It resizes images over 2400 px on the longest side and converts HDR photos to sRGB (HDR ones look grey and dim on many desktop screens), in place, keeping each name and format. It saves the full-size originals to the backup folder first. Fix any `ERROR` or `SKIP` line. In step 5, report the folder size before and after. GitHub rejects files over 100 MB, so nothing that big can be left.

### Formatting and syntax
- The first body line is an italic quote with curly quotes: `*“...”*`.
- Keep exactly one copy of the standard `.responsive-video` `<style>` block, copied from the latest published update, straight after the quote.
- Sections use `#` headings and subsections use `##`, with a space after the `#` and a blank line before and after each heading.
- Vimeo embeds:
  ```html
  <div class="responsive-video">
    <iframe src="https://player.vimeo.com/video/ID" title="..." allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>
  </div>
  ```
- Links: `[text](url)` with no space between `]` and `(`. Links to earlier updates use the full URL, `https://jess-rapson.com/updates/YYYY-MM-DD-month/`, and the file has to exist in `_updates/`. Turn bare URLs into Markdown links.
- Use blank lines between paragraphs, images and embeds. Don't leave trailing whitespace or runs of more than one blank line.

## 4. Copy-edit (spelling, grammar, flow)

Edit the way a careful friend would, not a ghostwriter. **Preserve the tone**: first person, conversational, dry humour, asides in parentheses, the occasional "yikes". Keep her jokes, opinions and structure.

Never turn prose into a bulleted or numbered list whose items start with bold text (`- **Point.** ...`). It reads as AI-generated. If a draft already has one, suggest rewriting it as prose.

- **Spelling: British English throughout.** Correct every American (or Canadian-only) spelling to British, for example:
  - *-ise/-isation*, not *-ize/-ization*: synthesise, organise, realise, prioritise, optimise, organisation
  - *-our*, not *-or*: behaviour, colour, favourite, neighbour, labour
  - *-re*, not *-er*: centre, theatre, metre, fibre
  - doubled *l*: travelled, travelling, modelling, labelled, cancelled
  - *-ce* nouns: licence, defence, offence, practice (noun) / practise (verb)
  - other common ones: programme (but computer *program*), grey, analyse, catalogue, cheque, tyre, aluminium, mum, sceptical, ageing, judgement, towards, while/whilst both fine
  - Don't change proper nouns, official names, titles of works, quotes or URLs (e.g. *World Health Organization*, *Center for AI Safety*), even when they use American spelling.
  - To catch them all, search the file for common American patterns (`grep -noiE '[a-z]iz(e|ed|es|ing|ation|ations)\b|\b(behavi|col|fav|flav|hon|hum|lab|neighb|rum|harb|endeav|arm|vap|cand)ors?\b|\b(behavi|col|fav|flav|hon|hum|lab|neighb)or(ed|ing|ful|ite|able|s)\b|\b(cent|theat|met|fib|lit|sab)ers?\b|\b(travel|model|label|cancel|fuel|signal|channel|level|total|dial|marvel|counsel|tunnel|equal)(ed|ing|er|ers)\b|\bprograms?\b|\bgray\b|analyz|\bcatalog\b|\blicense\b|\bdefense\b|\boffense\b|\bmom\b|skeptic|\baging\b|\bjudgment\b|\baluminum\b' _updates/<file>.md`). It prints the line number and the word matched. *program* is correct for software, so check that hit by hand and fix each hit that isn't a proper noun, quote or URL. Also read through for anything the pattern misses.
- **Grammar**: fix subject–verb agreement, missing words ("This month was invited" → "This month I was invited"), comma splices that read badly, and consistent tense.
- **Flow**: fix the same word repeated close together (rephrase one use), choppy runs of short sentences, unfinished sentences, and missing transitions between paragraphs.
- **Rough notes / bullets**: drafts often contain shorthand bullets (`- Aid worker on panel, very useful`). Turn them into prose **only where the meaning is unambiguous**, using only facts that are in the note. Don't add details, opinions or events. If a note is too terse to expand faithfully (e.g. `- Three continents!`, a bare book title, `Japanese Breakfast opener, Paprika`), collect these and **ask the user** what they want to say, or whether to cut it. Bullets that really are lists can stay as lists.
- Don't change: quotes, names, numbers, link targets, Vimeo IDs, or the meaning of anything.
- If a passage could reasonably go two ways, pick the lighter edit.

### Technical terms and jargon

Write for a curious reader who isn't in Jess's field. Every technical term, acronym, method, institution or niche reference needs to be **explained or linked** the first time it appears. If it's already explained or linked, leave it alone.

- **What counts**: ML/AI and statistics terms (*RAG, autoregressive, PCA, random forest, non-autoregressive*), policy and economics jargon (*SOEs, rent-seeking, CSOs*), lesser-known organisations (*ITU, HOT OSM, MoEF*), and hobby jargon (*Sports Diver, cave diving*). Everyday words and things most readers will know (*AI, Google, Toronto*) don't need anything.
- **How to fix it**, in the house style the published updates use:
  - **Link** the term to a good explainer, usually its Wikipedia page or the organisation's official site: `[random forest](https://en.wikipedia.org/wiki/Random_forest)`. Use a stable, reputable source, never a paywalled page or an SEO blog.
  - **Spell out acronyms** on first use, with the acronym in brackets: *combined sewer overflows (CSOs)*, *Ministry of Economy and Finance (MoEF)*.
  - **Add a short gloss** in parentheses or after a dash when a link alone wouldn't help the sentence make sense, keeping it light and in her voice: *PCA (a way of compressing lots of variables into a few)*.
  - If a term was explained in an **earlier update**, linking to that update (full `https://jess-rapson.com/updates/...` URL) is good, as `[BioScanCast](https://jess-rapson.com/updates/2026-04-30-april/)` does.
- Explain or link only the **first** occurrence, and don't over-link: aim for one link per term, and avoid stacking links in a single sentence.
- **Check every link you add**: make sure the page exists and is about the right thing (fetch it, or for Wikipedia, check the exact article title). Don't guess URLs. If you can't verify a link, use a gloss instead.
- If you don't know what a term means in Jess's context (an internal project name, an in-joke), **ask** rather than guessing.
- In step 5, list the terms you linked or glossed (term → link or gloss), so the user can veto any.

## 5. Show the changes and settle open questions

- Rerun `check_update.py` and confirm there are no ERRORs.
- Show the user:
  1. A short summary of the structural fixes: move/rename, front matter, image paths, captions, syntax, images shrunk or converted from HDR.
  2. The prose edits, as a readable diff against the saved original (`diff -u <scratchpad>/<file>.orig _updates/<file>.md`, or a before → after list for the wording changes). Don't dump the whole file.
  3. The technical terms you linked or glossed (term → link or gloss).
  4. Open questions: unclear notes, terms you couldn't explain confidently, likely factual slips, missing captions, missing images, unused images.
- **If there are open questions, stop and wait for the answers.** Then apply them and run the check again.
- **Don't ask for approval to publish.** With no open questions, or once they're answered, go straight on to steps 6 and 7.

## 6. Bring the projects it mentions up to date (every run, before pushing)

Never skip this step. Check whether the finished update mentions or discusses any project that already has a post in `_posts/`, and fold what it says into those posts, without asking first.

1. List the candidate posts:
   ```bash
   python3 .claude/skills/write-project/scripts/projects_in_update.py _updates/<file>.md
   ```
   The matching is crude (generic words like *research* or *Canada* cause false hits), so **read the update yourself** and decide which projects it actually discusses. Look for nicknames, partners and follow-on work the terms miss too (e.g. *NileNet* or *MAPs* for INFLOW, *BioScanCast*). A passing mention counts if it says something new about the project (an outcome, a talk, a paper, a deployment, a setback). A word that merely matches doesn't.
2. For each project it really discusses, run the **`update-project`** skill on that post in **single-update mode** (see that skill's "Single-update mode" section), with this update as the only source. Run them one after another. **Edit and check only: don't commit or push yet**, because step 7 publishes everything together.
   - If the post is still a stub (`find_stubs.py` says `STUB`), run **`write-project`** on it instead, also without committing (stubs are written up from all the updates, not just this one). Don't skip it.
3. Every edited post must pass `check_post.py` with no ERRORs. If one can't be fixed, leave that post out of the push and report it.

## 7. Commit and push (publishes to the live site)

Pushing to `updates` publishes the site: `.github/workflows/auto-merge.yml` merges `updates` into `master` (the live branch) and deploys to GitHub Pages. **Never push straight to `master`**, because that would make the branches diverge.

- Push automatically once step 5's open questions are settled, step 6 is done and `check_update.py` shows no ERRORs. The user has asked for this, so don't wait for confirmation.
- Commit the update with its images, then each project post separately, and push once:
  ```bash
  git add _updates/<file>.md assets/images/updates/<year>/<month>/
  git commit -m "Add <Month YYYY> update"
  git add _posts/<post>.md
  git commit -m "Update <project> project post from <Month YYYY> update"   # once per post
  git push origin updates
  ```
  If git tracked the draft, stage its removal from `_drafts/` in the first commit too. Don't stage other drafts, `STATE.md`, `.claude/` or unrelated changes.
- If the push is rejected because the remote is ahead, `git pull --rebase origin updates` and push again. If there's a conflict, stop and tell the user.
- Check the deploy: `gh run list -R rapsoj/jess-rapson-site --workflow auto-merge.yml --limit 1` if `gh` is set up. It takes a minute or two.
- Update the "Current state" line in `STATE.md` (newest published update, any remaining drafts). Don't commit it.
- Report the commit hashes and live URLs (`https://jess-rapson.com/updates/<file-without-.md>/`), the projects updated and what was added to each, the ones considered and rejected as false matches, and any stubs written up. If no projects matched, say so.
