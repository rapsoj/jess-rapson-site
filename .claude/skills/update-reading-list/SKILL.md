---
name: update-reading-list
description: Update the site's reading list (reading.md, /reading/) from the completed tasks in Jess's Microsoft To Do "Books" list (fetched through Composio), or from a pasted list of completed books, then commit and push. Use when the user asks to update, sync or refresh the reading list or books page, or pastes a "Completed" book list.
---

# Update reading list from Microsoft To Do

`reading.md` is a Markdown table (`| Book | Date finished |`, ending with `{: .reading-table}`). The source of truth is the **completed** tasks in the Microsoft To Do list **"Books"** (shown in To Do as `📚 Books`). The task title is used verbatim as the book name (it usually includes the year, e.g. `House of Leaves (2000)`). "Date finished" (`Nov 12, 2026` format) is the task's **due date** when it has one, because Jess sets the due date to the day she finished when she logs a book late. Otherwise it's the `completedDateTime`. To Do stores due dates as local midnight in UTC (`2026-08-30T23:00` means Aug 31 in summer time), so the script rounds them to the nearest midnight.

The table is **rebuilt from scratch every run** from *all* completed books, not just the new ones, because Jess sometimes renames books retrospectively. Rows are sorted by completion date, newest first.

Everything goes through `scripts/sync_reading.py`. It takes either source, converts it to the pasted-list format below, and then runs the same comparison and update code on both. **This skill never changes anything in Microsoft To Do**: use only the read tools below, never create, update or complete tasks.

```
## Completed
### 2026
- [x] Five Ways to Forgiveness (2015) — 2026-12-16
```

## Source A: Microsoft To Do via Composio (default)

1. **Find the tools.** Load the Composio skill, then call `COMPOSIO_SEARCH_TOOLS` for "list task lists in Microsoft To Do" and "list completed tasks in a Microsoft To Do task list" (new session). Use the returned slugs, currently `MICROSOFT_TODO_LIST_TASK_LISTS` and `MICROSOFT_TODO_LIST_TASKS`. If `microsoft_todo` has no active connection, call `COMPOSIO_MANAGE_CONNECTIONS`, give the user the link and **stop**. Don't fall back to any other connector.
2. **Find the list.** Call `MICROSOFT_TODO_LIST_TASK_LISTS`, following `next_cursor` until it is null. Pick the list whose `display_name` is "Books" once emoji, punctuation and case are ignored. If there's no match, or more than one, show the list names and ask the user which to use. Then pass `--list "<name>"`.
3. **Fetch every completed task.** Call `MICROSOFT_TODO_LIST_TASKS` with `list_id`, `filter: "status eq 'completed'"` and `top: 100`. While the response has a non-null `next_cursor` (or `has_more: true`), call again with the same arguments plus `cursor: <next_cursor>`. If any call fails, **stop and report it**. Never carry on with the pages you have.
4. **Save the raw responses** to the scratchpad (not the repo), e.g. `<scratchpad>/books_fetch.json`. Copy the values exactly as returned, in page order:
   ```json
   {
     "list": {"display_name": "📚 Books", "id": "<list id>"},
     "task_pages": [
       {"cursor_sent": null,
        "response": {"successful": true, "error": null,
                     "data": {"has_more": true, "next_cursor": "<cursor>", "items": [
                       {"title": "...", "status": "completed",
                        "completed_date_time": {"date_time": "2026-12-16T00:00:00.0000000", "time_zone": "UTC"},
                        "due_date_time": {"date_time": "2026-12-15T23:00:00.0000000", "time_zone": "UTC"},
                        "last_modified_date_time": "2026-12-16T18:44:00.4854756Z"}
                     ]}}},
       {"cursor_sent": "<cursor from the page before>", "response": {...}}
     ]
   }
   ```
   Each item needs `title`, `status`, `completed_date_time`, `due_date_time` (copy it as returned, `null` if the task has none) and `last_modified_date_time` (which breaks ties between books finished on the same day). Including `id` is optional, but if present it lets the script catch a task that appears on two pages.
5. **Dry run** from the repo root:
   ```bash
   python3 .claude/skills/update-reading-list/scripts/sync_reading.py --composio <scratchpad>/books_fetch.json
   ```
   Before it compares anything, the script checks the fetch and **aborts without writing** in any of these cases: a page wasn't successful; there are no pages; the cursor chain is broken; the last page still has a `next_cursor` or `has_more`; a task isn't completed or has no `completedDateTime`; the list name is wrong; there are no completed books at all. A failed fetch is never treated as an empty list. If it aborts, fix the fetch (re-run step 3) rather than working around it. Add `--show-paste` to see the converted list.

## Source B: pasted list

The user may paste an export of the Books list in the format above instead. If they do, skip Composio, save the paste to `<scratchpad>/books_paste.md` and run:
```bash
python3 .claude/skills/update-reading-list/scripts/sync_reading.py --paste <scratchpad>/books_paste.md
```
`- [ ]` (not completed) lines are ignored. A `- [x]` line without ` — YYYY-MM-DD` aborts the run.

## Review, write, publish (both sources)

1. **Review the dry-run summary with the user.**
   - **ADD**: a new title and date. **RENAME**: same date, different title. The pairing is a guess, and the source title wins. **REDATE**: same title, different date.
   - **REMOVE** lines are books on the site that aren't in the completed list (for example, books deleted or un-ticked in To Do). Don't drop them silently: ask the user to confirm the removal, or to re-add or complete the book in To Do and re-run.
   - **KEEP** lines are typos. When a source title differs from the site's only by a small spelling or capitalization fix that the site already has right (`Anandmath` vs `Anandamath`, `Dispossesed` vs `Dispossessed`, `is` vs `Is`), the script keeps the site's spelling. Mention these to the user. A changed number (year, `trans.` date) is always a real rename.
2. **Write.** Do this once the user confirms, or straight away if there are no REMOVE lines. Use the same source argument as the dry run:
   ```bash
   python3 .claude/skills/update-reading-list/scripts/sync_reading.py --composio <file> --write
   ```
   With REMOVE lines, `--write` refuses to run until you add `--confirm-remove`, which you may only do after the user has confirmed. The script replaces `reading.md` through a temp file and `os.replace`, so the write works even when `reading.md` is an iCloud placeholder. In that case (`ls -lO` shows `dataless`), it uses `git show HEAD:reading.md` as the base. Front matter and `{: .reading-table}` are left untouched.
3. **Publish.** Pushing to `updates` publishes to the live site (see STATE.md).
   - If the user's request already asked to commit/push, do it without asking again. Otherwise show `git diff --stat reading.md` and ask first.
   - Stage only `reading.md` (`git add reading.md`), commit with the message `Update reading list`, then `git push origin updates`.
   - Report the commit hash. If `reading.md` had other uncommitted edits beforehand, they go into the same commit, so mention that.
