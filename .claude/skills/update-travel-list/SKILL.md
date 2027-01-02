---
name: update-travel-list
description: Update the site's travel list (travel.md, /travel/) with cities and towns Jess has visited, found in the published monthly updates in _updates/ or given as a pasted list of places, then commit (and push once approved). Only adds places, never removes them. Use when the user asks to update, sync or refresh the travel list or travel page, or lists places to add to it.
---

# Update travel list from the monthly updates

`travel.md` is a Markdown table (`| City | Country | Continent |`, ending with `{: .reading-table}`), sorted A–Z ignoring accents. There are no dates. The source is what Jess says about her travels in `_updates/`, or a list she pastes.

**Microsoft To Do is not a source.** Its "Travel" list is a wish list ("Visit Amano aquarium in Lisbon"), not a record of places she has been, so don't fetch it.

The table also holds places that no update mentions, such as trips from before May 2024. A place missing from the updates is therefore never a reason to remove it: this skill only **adds** rows. Make a removal or correction by hand, and only when the user asks for it.

## Source A: monthly updates (default)

1. **Scan** from the repo root:
   ```bash
   python3 .claude/skills/update-travel-list/scripts/sync_travel.py --scan [--since YYYY-MM]
   ```
   It prints, by update, the sentences that use a travel word and a name that isn't in the table. It takes under a second, so scan everything unless the user names a month. The output is noisy, and can miss a place with no travel word near it (for example, a photo caption: *We found this little store in Marseille*). So also read in full any update newer than the last change to the table (`git log -1 --format=%as -- travel.md`), captions included.
2. **Pick the places.** Add one only if the text shows that Jess was **physically there**.
   - **Add**: cities, towns and villages where she stayed, visited, presented or dived (*a very long weekend diving in Wraysbury*).
   - **Don't add**: places she only studied or modelled (*sewer overflows in Chichester*), planned to go to, passed on the way, or where someone else went (*my colleagues still attended the Evian Summit*).
   - **Regions, landmarks and resorts** (*Cotswolds, Kent, Puglia, Durdle Door*) aren't cities. Use the town, if the update names it.
   - **Unclear**: ask, quoting the sentence. Don't guess.
   - **Drafts** in `_drafts/` aren't published, so leave them out unless the user asks.
3. **Write one place per line** to `<scratchpad>/places.txt`, as `City | Country | Continent`:
   ```
   Marseille | France | Europe
   ```
   Use the usual English name with its accents (*Bruges*, *Córdoba*). Spell countries as the table does (*United Kingdom*, *United States*). Continents are Africa, Antarctica, Asia, Europe, North America, Oceania and South America. The continent is geographic, so the Canary Islands are `Spain | Africa`.

## Source B: pasted list

If the user gives the places themselves, skip the scan. Fill in any missing country or continent, and ask if a name could mean more than one place (*London* is in the table twice). Then save the list in the same format.

## Review, write, publish (both sources)

1. **Dry run**:
   ```bash
   python3 .claude/skills/update-travel-list/scripts/sync_travel.py --add <scratchpad>/places.txt
   ```
   - **ADD** is a new row. Check any marked `NEW COUNTRY` or `same name as`.
   - **HAVE** is already in the table and is skipped.
   - It **aborts without writing** if a line is malformed, the continent is unknown, or the country is spelled or placed differently from the table. Fix the line rather than working around it.
2. **Write**: run the same command with `--write`. Places that are clear from the updates don't need confirming first. Hold back the unclear ones and ask about them in the report.
3. **Publish.** Pushing to `updates` publishes to the live site (see STATE.md).
   - If the user asked for a commit, make it without asking again. Push only if they asked for that too; otherwise ask.
   - Stage only `travel.md`, commit with the message `Update travel list`, and report the hash. If `travel.md` already had uncommitted edits, they go into the same commit, so mention that.
4. **Report** each place added with the update it came from, and the unclear ones with the sentence that mentions them.
