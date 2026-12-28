# Nightly sync trial, 2026-12-27 (scheduled cloud run)

1. REPO: worked. The add_repo tool was not available in this session (tool search: "No matching deferred tools found"), but the repo was already attached and cloned on main, so it wasn't needed. `sync-trial` had to be fetched explicitly: `git fetch origin '+refs/heads/sync-trial:refs/remotes/origin/sync-trial'`. This file being on GitHub shows the push worked.
2. ADOBE LISTING: worked. 17 items: 3 folders, 10 designs, 4 ignored files. All 10 modifyDates match state.json; nothing new or missing.
3. ADOBE PREVIEW: worked. A 256 px jpg of "Poppy 1 flower.aic" was saved to a file (it was also shown in the conversation). Extra check of that file against the saved baseline: sync.py check exit code 3.
4. SCRIPT: worked. check and apply both exit 0: 12 regions red to purple, no line movement, 6 pictures updated (poppy-tile, poppy-pair, dado-poppy-green, dado-poppy-cream, dado-poppy-panel, dado-poppy-panel-home). Looked at poppy-tile and dado-poppy-cream: all petals purple, raised lines and other colors unchanged, no obvious red halo. The other four were not looked at. opencv 5.0.0 was already installed. accept not run.
5. PREVIEW PAGE: worked. get_artifact and list_files both answered (version 1798415853-1608, read: owner). Nothing published, so publishing itself is untested.
6. COMMIT AND PUSH: see the commit holding this file.

The purple poppy pictures on this branch are pretend. Do not merge this branch.
