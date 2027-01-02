---
name: update-travel-list
description: Update the site's travel list (travel.md, /travel/) from the "Cities" tab of Jess's Google Sheet of places visited (read through Composio), then commit and push. Use when the user asks to update, sync or refresh the travel list, travel page or list of cities.
---

# Update travel list from Google Sheets

`travel.md` is a Markdown table (`| City | Country | Continent |`, ending with `{: .reading-table}`), sorted A–Z ignoring accents. The source of truth is the **"Cities"** tab of Jess's Google Sheet, which has the same three columns. The table is **rebuilt from the whole tab every run**.

- **The sheet's link is in `STATE.md`** (the Travel row of the site map). `STATE.md` is local only. This repo is public, so never put the link or ID in this skill, a script or a commit message. If it isn't in `STATE.md`, ask the user for it.
- The sheet's other tab, "England Counties", is a checklist by county. The site doesn't use it.
- **This skill never changes the sheet.** Use only the read tool below.
- The monthly updates and the To Do "Travel" list (a wish list) are not sources.

## Steps

1. **Find the tool.** Load the Composio skill, then call `COMPOSIO_SEARCH_TOOLS` for "read cell values from a Google Sheets spreadsheet tab" (new session). Use the returned slug, currently `GOOGLESHEETS_VALUES_GET`. If `googlesheets` has no active connection, call `COMPOSIO_MANAGE_CONNECTIONS`, give the user the link and **stop**. Don't fall back to any other connector.
2. **Read the tab** with `spreadsheet_id` and `range: "Cities!A:C"`. If the call fails, **stop and report it**. If the tab has been renamed, list the tabs (`GOOGLESHEETS_GET_SHEET_NAMES`) and ask which to use.
3. **Save the response** to the scratchpad (not the repo), e.g. `<scratchpad>/cities.json`. Copy every row exactly as returned, including mistakes and duplicates:
   ```json
   {"successful": true, "error": null,
    "data": {"range": "Cities!A1:C157",
             "values": [["City", "Country", "Continent"],
                        ["Marseille", "France", "Europe"]]}}
   ```
4. **Dry run** from the repo root:
   ```bash
   python3 .claude/skills/update-travel-list/scripts/sync_travel.py <scratchpad>/cities.json
   ```
   It **aborts without writing** if the read failed, the tab or columns are wrong, a row is incomplete, a continent is unknown or there are no places. Fix the fetch, or ask the user to fix the row in the sheet, rather than working around it. If it notes that fewer rows were saved than the tab has, check that the missing ones really are blank.
5. **Review the summary.**
   - **ADD**: a new place. Check any marked `NEW COUNTRY`.
   - **REMOVE**: on the site but not in the sheet. Don't drop it silently: ask the user to confirm, or to add it to the sheet and re-run. A REMOVE can also mean a row was missed in step 3, so check that first.
   - **KEEP**: the site already has a correction that the sheet doesn't, either a small spelling fix (`Johannesberg` → Johannesburg) or a country's continent (Guatemala is in North America). The site's version stays. Mention these so the user can fix the sheet.
   - **CHANGE**: a different continent for a place on the site.
   - **DUPLICATE**: in the sheet twice, listed once.
6. **Write.** Run the same command with `--write`, straight away if there are no REMOVE lines. With REMOVE lines it refuses until you add `--confirm-remove`, which you may only do after the user has confirmed.
7. **Publish.** Pushing to `updates` publishes to the live site (see STATE.md).
   - If the user's request already asked to commit or push, do what it asked without asking again. Otherwise show `git diff --stat travel.md` and ask first.
   - Stage only `travel.md` (`git add travel.md`), commit with the message `Update travel list`, then `git push origin updates`.
   - Report the commit hash, what was added, and the KEEP and DUPLICATE lines. If `travel.md` had other uncommitted edits beforehand, they go into the same commit, so mention that.
