---
name: add-draft-images
description: Add image tags to partly written monthly update drafts in _drafts/, one for each image in the matching assets/images/updates/<year>/<MM>-<month>/ folder that the draft doesn't already use. Each tag gets a placeholder *Caption.* line under it, as in the template. Adds nothing else (no written captions, prose or other edits), and doesn't publish or commit. Use when the user asks to add, fill in, insert or populate the images or image tags in an update draft. To review or publish a draft, use review-update.
---

# Add image tags to update drafts

Run the script from the repo root. With no arguments it handles every dated draft; pass a file to do just one.

```bash
python3 .claude/skills/add-draft-images/scripts/add_images.py --dry-run
python3 .claude/skills/add-draft-images/scripts/add_images.py [_drafts/YYYY-MM-DD-month.md]
```

- The year and month come from the draft's filename (`2026-08-31-august.md` → `assets/images/updates/2026/08-august/`). Files without a dated name, such as the blank template `draft.md`, are skipped.
- Each image gets the template's two-line block:
  ```
  ![no-alignment]({{ '/assets/images/updates/YYYY/MM-<month>/name.png' | absolute_url }})
  *Caption.*
  ```
- Blocks go in filename order, straight after the template's placeholder image block, or at the end of the file if the placeholder is gone. The user moves them to where they belong.
- Images the draft already uses are skipped, so it is safe to run again after adding more images.
- The script only lists filenames and never opens the images, so iCloud placeholders in the image folder don't matter.

**Only add these blocks.** Leave `*Caption.*` as it is for the user to fill in. Don't write captions, move or reword text, remove the placeholders, change `last_modified_at`, or rename, resize or convert images. Don't commit or push.

Then report how many tags were added to each draft, and pass on anything the script says it skipped (missing folders, files browsers can't show, such as HEIC).
