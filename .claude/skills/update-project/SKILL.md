---
name: update-project
description: Update an existing project post in _posts/, named by the user, with everything the monthly updates in _updates/ have said about the project since (or beyond) what the post already covers. It keeps and reworks the existing content and reuses images from the updates, restructuring the post into the same arc as write-project (problem, what was tried, what worked, results, impact, lessons and algorithmic governance). It may also refresh the Project Overview table, keeping it brief and in house style. When the run is done, it commits and pushes to the updates branch, which auto-merges into master (the live/main branch) and deploys. Use when the user asks to update, extend, add to, refresh or bring up to date a named project post or project page. Can also run in single-update mode, folding in just one named update (review-update uses this before publishing an update).
---

# Update an existing project post from the monthly updates

This skill does exactly what **`write-project`** does (`.claude/skills/write-project/SKILL.md`), but starts from a post that already has content. **Read that skill first.** Its rules apply here unchanged unless this file says otherwise: the golden rule (every fact comes from the updates, the post itself or the user), the story arc, the algorithmic-governance lessons, voice, British English, jargon, images, the checks, and commit and push. Its scripts are shared:

```
.claude/skills/write-project/scripts/gather_sources.py
.claude/skills/write-project/scripts/check_post.py
```

Read `STATE.md` first if it isn't already in context. Run `ls -lO` on a file before reading it: if it shows `dataless`, it's an iCloud placeholder, so ask the user to **Download Now** in Finder.

## Updating all projects

When the user asks to update **all** (or several) projects, go through **every** post in `_posts/`, stubs included. Don't triage by keyword alone: run `gather_sources.py` for each post and read the hits, since many projects are only mentioned through a link to the post or its report, or alongside a companion project.
- A post with content: run this skill on it.
- A **stub** (`find_stubs.py` says `STUB`) that the updates discuss: run **`write-project`** on it. Don't skip it.
- A post the updates say nothing new about: leave it, and list it in the report as checked with nothing to add.

## Single-update mode

By default the skill looks at **every** update. In **single-update mode** it looks at **one** update only: the one being reviewed when `review-update` calls it, or one the user names ("update INFLOW from the July update"). Use it whenever a specific update is given as the source. If the post is a stub, run `write-project` instead (it needs all the updates, not just one).

In this mode everything below applies, with these changes:
- **Step 3**: search only that update: `gather_sources.py <post> --only _updates/<file>.md` (add `--terms` for nicknames as usual). Read the whole update, not only the hits, but **don't read or draw on any other update or draft**. The source map has just this update in it.
- **Step 4**: the existing post is the baseline. Add what this update says that's new, update anything it supersedes, and keep restructuring light: fit the new material into the existing arc rather than rewriting the post. Change an overview cell only if this update supports it.
- **If the update adds nothing new** about the project (it only repeats what the post says, or the match was a false positive), make no edit and no commit, and say so in the report.
- The commit message is `Update <project> project post from <Month YYYY> update`.
- **When `review-update` calls this skill, stop after the checks: don't commit or push.** It publishes the update and the project posts together.

## 1. Find the post the user named

- Match the name against the posts' titles, slugs and tags: `grep -il "<name>" _posts/*.md`, and `ls _posts`. Project nicknames count too, e.g. "INFLOW" → `2024-08-28-inflow-white-nile.md`.
- If exactly one post matches, use it. If several match, or none, ask the user which one. Don't guess.
- Save an untouched copy: `cp _posts/<file> <scratchpad>/<file>.orig`.
- Check the branch is `updates` (`cat .git/HEAD`).

## 2. Inventory what the post already has

Before gathering anything new, list:
- every **fact and claim** in the current body (section by section),
- every **image and Vimeo embed** it already uses (paths and captions),
- the **date range** the post covers (its date and `last_modified_at`, plus the latest event it mentions),
- the current **Project Overview** rows.

This is what you must carry forward. Nothing in it gets dropped unless a later update shows it's wrong or out of date. In that case, replace it and list the change in the report.

## 3. Gather everything the updates say

Follow `write-project` step 2 (`gather_sources.py <post> --drafts`, then widen the net with `--terms` for nicknames, partners, places, people and model names). For an established project, expect mentions across many months, often in passing ("Continuing progress on X", "Other Work") and under different names (e.g. *NileNet* → *INFLOW-AI*). Read every hit in full, and also:

- **Sections that mention the project in a list or a single line** (year-end "things done" lists, summaries at the top of an update). These often confirm outcomes such as "paper published", "deployed" or "protocol written".
- **Later work that builds on the project** (a paper, a talk, a follow-on project, a research agenda), which belongs in Impact or Lessons.
- **Images in an update's folder that the update meant to show but mislinked**, e.g. the same file used twice while a sibling file sits unused. View both with Read, and use the right one if it's clearly the intended image. Mention it in the report.

Build the chronological **source map** as in `write-project`, and mark which items are **new** (not in the post yet).

## 4. Restructure and extend

Merge the existing content and the new material into one story using `write-project`'s arc (opening, `# The Problem`, `# <what was tried / built>`, `# Results`, `# Impact`, lessons). The goal is a post that reads as if it was written in one go, with no "Update:" sections bolted on the end.

- **Check every image path the post already uses**, as well as the new ones. `check_post.py` catches case mismatches and paths git tracks under a different case (see `write-project`'s Images section). Fix these with `git mv -f`, not by editing the path to match a broken file.
- **Keep the existing text** wherever it still holds. Move it into the right section, and lightly edit it for flow, tense and British English. Keep its images (with captions on the very next line).
- **Add the new material** where it belongs in the arc, with the update images that go with it. Don't repeat the same point or image twice.
- **Update anything that has been superseded**: tense ("the plan is to test…" → "I tested…") only when an update confirms it happened, and the status of the work.
- Where the existing text came from an update, link that update the first time the story draws on it.
- Leave drafts out, as in `write-project`. Facts that appear only in `_drafts/` go in the report, not the post.

### The Project Overview table (allowed here)

You may update the table so it reflects the project as it now stands:

- Keep the same rows, in the same order and format: `| **Motivation** | … |`, then **Model**/**Data**/**Output** (whichever the post uses), **Client**, **Status** and **Outcome**. Don't add new rows, and don't remove rows the post has.
- **Keep each cell to one line**, similar in length to the other posts' tables (roughly 10–35 words), with no full stop at the end, in a factual, compressed style. See the tables in `_posts/2026-03-22-tracking-conflict-displacement.md` and other complete posts.
- The **Outcome** cell is usually the one that changes: list the concrete results the updates confirm (deployed, used by whom, published, presented to whom), separated by commas. **Status** is `Complete` or `Ongoing`.
- Change a cell only when the updates support the change. List the before → after for each changed cell in the report.

### Front matter

- **Always set `last_modified_at` to today's date.**
- Fix obvious typos in tags (e.g. `spatio-temoral` → `spatio-temporal`) and in the summary sentence. Don't change the title, date or filename (they make up the URL), the categories or the banner credit.

## 5. Check, commit and push, report

Follow `write-project` steps 5–7 exactly:
- Run `check_post.py`, and fix every ERROR and the WARNs (including every American spelling).
- Reread the post against the source map and the step 2 inventory: **nothing from the old post went missing**, and every new fact traces back to an update.
- Commit and push to `updates`, which auto-merges into `master` (the live/main branch) and deploys. Don't wait for confirmation. Never push to `master` directly. Use the commit message `Update <project> project post`.
- Report as in `write-project` step 7, and also include:
  - what was **added** (by update month),
  - what existing content was **moved, reworded or replaced**, and why,
  - the before → after for each changed overview cell.
