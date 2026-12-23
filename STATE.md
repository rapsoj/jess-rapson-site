# STATE.md — how this website works and how changes get made

Quick orientation for new Claude sessions. Last surveyed: 2026-12-17.

## What it is

- Personal site for Jess Rapson, live at **https://jess-rapson.com** (`CNAME`).
- **Jekyll** static site on the **Basically Basic** theme (`remote_theme: mmistakes/jekyll-theme-basically-basic@1.4.5`), heavily customised locally.
- Hosted on **GitHub Pages** from `github.com/rapsoj/jess-rapson-site`. The `upstream` remote is the theme repo; never push there.
- No local build is needed for content changes. The GitHub Action builds and deploys.

## ⚠️ Gotcha: iCloud placeholders (read this first)

The repo is under `~/Desktop`, which syncs with iCloud. Many files are **cloud-only placeholders**: `ls -lO` shows the flag `compressed,dataless`. **Reading one blocks while it downloads, often long enough to hit a tool timeout.**

- Placeholders include `CNAME`, `Gemfile.lock`, `reading.md`, many `_includes/icon-*`, `_includes/cv/*`, some images, most of `_site/`, and **many `.git/objects`**. Because of those objects, `git log`/`git status` can hang.
- Before reading a file, check it: `ls -lO <path>`. Find all placeholders with:
  `ls -lOR . 2>/dev/null | awk '/^\.\//{d=$0} /dataless/{print d" "$NF}'`
- Read git metadata directly when you need it: `.git/config`, `.git/HEAD`. (`.git/logs/HEAD` is itself a placeholder.)
- Fix: in Finder, right-click the folder and choose **Download Now**, or ask the user to. macOS has no `timeout` command, so set a `timeout` on the Bash tool call instead.

## Branches & deploy pipeline

- Default/live branch: **`master`**. Working branch: **`updates`** (currently checked out).
- `.github/workflows/auto-merge.yml`: **pushing to `updates`** merges `updates` into `master` with `--no-ff`, builds with `actions/jekyll-build-pages`, and deploys to Pages. It can also be started by hand (`workflow_dispatch`).
- **Pushing to `updates` publishes to the live site.** Get the user's approval before pushing.
- `may-update` is an old feature branch.
- `_site/` is a stale local build output and is gitignored. Ignore it.

## Site map → files

| Nav item | Source file | Content lives in |
|---|---|---|
| Home | `index.html` (layout `home`) | Intro text and buttons in front matter. Lists `_posts` with pagination (10 per page). |
| Projects | `projects.md` → `/posts/` | `_posts/YYYY-MM-DD-slug.md` |
| Updates | `updates.md` → `/updates/` (layout `updates`, grouped by year) | `_updates/YYYY-MM-DD-month.md` (collection) |
| Life ▸ Art | `creative/art.md` → `/creative/art/` | `_data/art.yml` (list of `src`/`alt`/`caption`) + `assets/images/creative/art/` |
| Life ▸ Reading | `reading.md` | Markdown table `\| Title (Year) \| Mon D, YYYY \|`, newest first. Generated from the MS To Do "Books" list (fetched through Composio) by the `update-reading-list` skill (`.claude/skills/update-reading-list/`). Don't hand-edit it. |
| Life ▸ Travel | `travel.md` | Markdown table: City \| Country \| Continent, sorted A–Z |
| CV ▸ Mentions | `mentions.md` | Markdown lists ending with `{: .mentions-list}` |

- Navigation is set by `navigation_pages` in **`_data/theme.yml`**, which supports dropdown `children`. The menu is rendered by `_includes/navigation.html`.
- Unused or leftover: `_learning/`, `_life/` (mostly empty), `learning.md`, `life.md`, `contact.md` (theme sample text), and `_data/cv.json` (theme CV layout). `_config.yml` also defines a `recipes` collection that has no folder.
- `TODO/TODO.txt` holds the user's backlog of site ideas.

## Common changes

### Monthly update (the most frequent change)
Use the **`review-update`** skill (`.claude/skills/review-update/`). It moves a draft into `_updates/`, fixes paths, formatting and prose, and then commits and pushes once the user approves. `scripts/check_update.py <file>` runs the mechanical checks on its own. After pushing, it runs `write-project/scripts/projects_in_update.py` to find the project posts the update discusses and runs `update-project` in single-update mode on each.

1. Drafts go in `_drafts/` (for example, `_drafts/2026-07-31-july.md`). Drafts are **not published**.
2. To publish, move the file to `_updates/YYYY-MM-DD-<month>.md`. Name it after the **last day of the month** (for example, `2026-07-31-july.md`). URL: `/updates/<filename-without-.md>/`.
3. Front matter (the `update` layout is applied by default in `_config.yml`):
   ```yaml
   ---
   title: "2026 July"
   last_modified_at: 2026-11-15
   ---
   ```
4. Conventions used in every update:
   - The first line is an italic quote: `*“...”*`.
   - A `<style>` block for `.responsive-video` is copied into each post. Vimeo embeds go in `<div class="responsive-video"><iframe src="https://player.vimeo.com/video/ID" ...></iframe></div>`.
   - Sections are `#` headings (New Projects / Old Projects / Etc. and similar), with `##` subsections.
   - Images:
     ```
     ![no-alignment]({{ '/assets/images/updates/YYYY/<month>/name.png' | absolute_url }})
     *Caption in italics on the next line.*
     ```
   - Images live in `assets/images/updates/<year>/<lowercase month>/`.
   - Links to earlier updates use full URLs, such as `https://jess-rapson.com/updates/2026-04-30-april/`.
5. Current state: the newest published update is **2026 June**. **July 2026 is a draft** with rough bullet notes. Its images folder `assets/images/updates/2026/july/` **does not exist yet**, and it has a typo, `weird.pngp`.

### New project post
- File: `_posts/YYYY-MM-DD-slug.md`. The `post` layout is applied by default.
- Front matter: `title`, `image.path` and `image.thumbnail` (`/assets/images/projects/<slug>.jpg`), `image.credit.name`/`url` (the banner artwork is credited to ArtStation artists), `categories` (for example, `Prediction`), `tags`, and `last_modified_at`.
- Extra images go in `assets/images/projects/<slug>/`.
- To turn a stub post (overview table only) into a full write-up from the monthly updates, use the **`write-project`** skill (`.claude/skills/write-project/`). `scripts/find_stubs.py` lists stub posts, and `scripts/gather_sources.py` finds where the updates discuss a project. When a run finishes, it commits and pushes to `updates` automatically, which publishes the post.
- To extend an existing project post that is named by the user with later material from the updates (and refresh its overview table), use the **`update-project`** skill (`.claude/skills/update-project/`). It shares `write-project`'s scripts and rules, and also pushes automatically. With a named update it runs in single-update mode (`gather_sources.py --only`), looking at that update alone.

### Art gallery
- Add the image to `assets/images/creative/art/`, then add a `- src: /assets/images/creative/art/<file>` entry to `_data/art.yml`. `alt` and `caption` are optional.

### Styling
- **`assets/stylesheets/main.css`** is the single stylesheet. It is the compiled theme CSS with custom rules added to it, for example `.art-gallery` around line 373 and `.mentions-list` around line 570. There is no `_sass/` folder, so edit the CSS directly.
- Layouts are overridden locally in `_layouts/` (`update.html`, `updates.html`, `home.html`, and others). Includes are in `_includes/` (`head.html`, `navigation.html`, `page-intro.html`, `entry.html`).

### RSS / Atom feed
- `_includes/atom-feed.xml` is a custom Atom template that merges `site.posts` and `site.updates` (newest 20, `<style>` blocks stripped). `atom.xml` and `feed.xml` at the repo root both include it.
- `jekyll-feed` is still in `plugins` because the head `<link>` and the footer "Subscribe" link check for it. It skips generating its own feed because `atom.xml` already exists (`feed.path: atom.xml`).

### Site config
- `_config.yml` holds the title, URL, author, Algolia search, collections, and front-matter defaults. `liquid.error_mode: strict` is on, so a Liquid syntax error fails the build.
- The CV PDF is at `assets/other/cv.pdf`. The headshot is at `assets/images/headshot.png`.

## Local preview (optional)
`bundle exec jekyll serve` uses the `github-pages` gem from the `Gemfile`. `Gemfile.lock` is an iCloud placeholder, and the user doesn't normally preview locally, so pushing to `updates` is the usual way to check a change.
