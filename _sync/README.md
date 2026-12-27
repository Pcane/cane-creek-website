# Keeping the offline website in step with Adobe

Agreed with Peter 2026-12-27. The folder "Tiles - ready to make" in his Adobe files is the source for the design renderings on the `redesign` branch. **Only `redesign`. Never touch `main` or the live site.** Leave `_sync` out if redesign is ever merged to main.

`state.json` lists each design: Adobe id, the modifyDate last handled, its website picture, and where it sits in every wall picture. `baseline/` holds the Adobe preview last handled.

## Each run
1. `git pull` on `redesign`. Read this file and `state.json`.
2. Adobe connector: `adobe_mandatory_init`, then `asset_search` with entityScope CCAsset, filters.directoryIds = `folder` in state.json, sortBy modifyDate, limit 100. If the connector is missing or signed out, tell Peter that and stop.
3. Compare every file (not folders, not those in `ignore`):
   - **Same modifyDate:** nothing to do.
   - **Newer modifyDate:** a changed design. If an id is gone but the same name is there under a new id, treat it as the same design and update the id.
   - **Not in state.json:** a new design. Tell Peter once and ask if he wants a page. Do NOT build a page. Add its id to `reported` with name and date so it isn't raised again.
   - **A known design is missing from the folder:** tell Peter once (add to `reported`). Do not remove anything from the website.
4. For each changed design, call `asset_inline_preview` on its renditionURL with `_save_result_to_file: true` to get the picture as a file. Then:
   - `python3 _sync/sync.py check <key> <file>`, and LOOK at the old baseline and the new preview yourself.
   - **Color change only:** `apply`, open the updated pictures and check them, then `accept <key> <file> <modifyDate>`.
   - **LINES CHANGED (exit 3), or you can see new or moved shapes:** don't update pictures. The preview is only 256-512 px, too small for the site. Tell Peter what looks different and ask for the drawing as an SVG. Add id + modifyDate to `reported` so it is raised once per save, and leave the baseline alone.
   - **Nothing visibly different** (just re-saved): `accept` with the new date, no message.
   - If the raised-line color itself changed, the script won't do it. Tell Peter.
5. Don't "correct" colors that differ between Adobe and the site but did not change in Adobe. Example: the poppy's corner bars are tan in Adobe and corn yellow (#c29a35) on the site on purpose, matched to his fired G29v3 tile.
6. If a glaze color named in the page text is now wrong (poppy.html says "Red, green, deep blue and corn yellow"), don't rewrite it. Peter approves all wording. Point it out.
7. If a product picture has been swapped for a photograph of a real tile, never overwrite it. Tell Peter instead.
8. Commit to `redesign` and push (`git -c push.negotiate=true push origin redesign`). Then update the private preview artifact, slug 95fe2cd5-5d0f-44bc-95a8-5cdf33afaf3b, with `publish_files` in patch mode for just the changed img files (get base_version and shared_live from `get_artifact`; use `list_files` for the paths).

## Telling Peter
Plain words, short, inches and real tile names, no code talk. Say which designs changed, what changed, which pages show it, and anything he needs to decide. Send one before/after picture. **If nothing changed, no message and no notification.**

`sync.py` needs opencv: `pip install --break-system-packages opencv-python-headless`.
