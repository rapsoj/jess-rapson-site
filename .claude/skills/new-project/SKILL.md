---
name: new-project
description: Create a new project post in _posts/ from scratch, given only a project title, using what the monthly updates in _updates/ say about the project. Fills in the front matter and the Project Overview table in the same format as every other project post, writes the full post to write-project's rules, and dates it with the last update that mentions the project. The hero image is left blank for the user to add, so nothing is committed or pushed until it is there. Use when the user asks to create, add, start or write a new project post or page, or gives the title of a project that has no file in _posts/ yet. For a post that already exists, use write-project (stub) or update-project (full post).
---

# Create a new project post from a title

This skill makes the post that `write-project` and `update-project` assume already exists, then writes it. **Read `.claude/skills/write-project/SKILL.md` first.** Its rules apply here unchanged unless this file says otherwise: the golden rule (every fact comes from the updates or the user), the source map, the story arc, lessons, voice, no bold lead-ins, British English, images and checks. The scripts are shared too, in `.claude/skills/write-project/scripts/`. Run them from the repo root.

Read `STATE.md` if it isn't already in context, and check that the branch is `updates` (`cat .git/HEAD`).

**Input:** one or more project titles. If the user gave none, ask. With several titles, do steps 1–5 for each, then report once.

## 1. Make sure the post doesn't exist

Look through `ls _posts` and `grep -il "<key words>" _posts/*.md`. If a post for this project exists, use `write-project` or `update-project` instead. A post on a *related* project (an earlier version of the same tool, say) is fine: link to it, and don't repeat its story at length.

## 2. Gather the sources

```bash
python3 .claude/skills/write-project/scripts/gather_sources.py --title "<title>" --drafts
```

- The title is often not what the updates call the project. Pick up nicknames, clients, tools and acronyms from the first hits and rerun with `--terms "a,b,c"`. Keep going until a rerun finds nothing new. For example, "Automating Vulnerability Assessments for Disasters" is *eVCA* and *510* in the updates.
- Check year-end "things done" lists, and passages about talks or follow-on requests. They often mention a project without naming it.
- Read every real hit in full, view the images you plan to use, and build the source map as in `write-project` step 2. Drafts are hints only.
- If no published update mentions the project, stop and tell the user. Don't write a post from the title alone.

## 3. Create the file

**Date:** the date in the filename of the **most recent published update that mentions the project**, in any form, including one line in a list. Judge this by reading the hits, not by keyword: a passage about the project under another name counts, and one that only shares a word with it doesn't. Drafts don't count.

**Filename:** `_posts/<that date>-<slug>.md`. The slug is a short, lowercase, hyphenated version of the title, like the existing ones (`tracking-conflict-displacement`). Date, slug and category make up the URL, so get them right before publishing.

**Front matter and top of the post**, in exactly this layout:

```
---
title: "<Title in Title Case>"
image: 
  path: 
  thumbnail: 
  credit:
    name: 
    url: 
categories: 
  - <Category>
tags:
  - <tag>
  
last_modified_at: <today>
---

<One or two sentences: what was built, for whom, and why.>

<style> … the .responsive-video block, copied from _posts/2026-03-22-tracking-conflict-displacement.md … </style>

# Project Overview

| **Motivation** | … |
| **<Model, Data, Automation or Output>** | … |
| **Client** | … |
| **Status** | … |
| **Outcome** | … |
```

- **Hero image:** leave `path`, `thumbnail`, `name` and `url` blank. Never guess a file, reuse another post's image, generate one or invent a credit.
- **Title:** the user's wording, in title case.
- **Category:** reuse one that exists (`grep -A1 "^categories" _posts/*.md`). It decides the table's second row: `Prediction` → **Model**, `Data` → **Data**, `Automation` → **Automation**, `Policy` → **Output**.
- **Tags:** 5–12, lowercase: the client, place, topic, method, and any nickname the updates use. Quote a tag that is only digits (`"510"`), or YAML reads it as a number. The other skills find the project again through these.

**The table** has these five rows, in this order, with no header row. Each cell is one line of roughly 10–35 words with no full stop, in the compressed style of the other posts:
- **Motivation**: the problem in the world, not the history of the project.
- **Model / Data / Automation / Output**: what was made.
- **Client**: who it was for, with the acronym in brackets. If the updates don't name the client, write `TBD` and ask.
- **Status**: `Complete` or `In Progress`, as of the latest update.
- **Outcome**: concrete results the updates confirm, separated by commas. Plans and hopes aren't outcomes. Write `TBD` if there are none.

## 4. Write the post

Follow `write-project` steps 3 and 4, putting the write-up straight after the table. The length follows the material: a project with two or three short mentions gets a few hundred words. Leave out any stage the updates don't cover and list it in the report. When a published update states a plan and no later one confirms it, write it as a plan with its date, or leave it out.

## 5. Check

```bash
python3 .claude/skills/write-project/scripts/check_post.py _posts/<file>.md
```

Until the hero image is added, the only ERRORs should be the two about the blank `image.path` and `image.thumbnail`. Fix everything else, then check each paragraph and table cell against the source map.

## 6. Stop before publishing

**Don't commit or push while the hero image is blank.** Pushing to `updates` deploys the live site, and a post with a blank image shows a broken banner there and on the home page. Leave the file uncommitted and report.

When the user says the image is in place:
1. Fill in `path` and `thumbnail` (normally `/assets/images/projects/<slug>.jpg`, matching the real filename's case and extension) and the artist's name and link. Ask for the credit if it wasn't given.
2. Run `git add` on the post and the image, then `check_post.py` again. It must report no ERRORs.
3. Commit and push as in `write-project` step 6, with the message `Add <project> project post`.

## 7. Report

For each post:
1. The file, its date, and the update that set the date.
2. The filename to save the hero image under (`assets/images/projects/<slug>.jpg`), and that the artist's name and link are needed too.
3. The updates and images used.
4. Gaps and questions: `TBD` cells, stages the updates don't cover, contradictions between updates, and anything found only in drafts.
