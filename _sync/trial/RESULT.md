# Nightly sync trial, 2026-12-27 (scheduled cloud run)

1. REPO: worked. The add_repo tool was not available in this session (tool search: "No matching deferred tools found"), but the repo was already attached and cloned on main, so it wasn't needed. `sync-trial` had to be fetched explicitly: `git fetch origin '+refs/heads/sync-trial:refs/remotes/origin/sync-trial'`. This file being on GitHub shows the push worked.
2. ADOBE LISTING: worked. 17 items: 3 folders, 10 designs, 4 ignored files. All 10 modifyDates match state.json; nothing new or missing.
3. ADOBE PREVIEW: worked, but see the problem below. The default call saved a 256 px jpg of "Poppy 1 flower.aic" to a file (it was also shown in the conversation).
4. SCRIPT: worked. check and apply both exit 0: 12 regions red to purple, no line movement, 6 pictures updated (poppy-tile, poppy-pair, dado-poppy-green, dado-poppy-cream, dado-poppy-panel, dado-poppy-panel-home). Looked at poppy-tile and dado-poppy-cream: all petals purple, raised lines and other colors unchanged, no obvious red halo. The other four were not looked at. opencv 5.0.0 was already installed. accept not run.
5. PREVIEW PAGE: worked. get_artifact and list_files both answered (version 1798415853-1608, read: owner). Nothing published, so publishing itself is untested.
6. COMMIT AND PUSH: see the commit holding this file.

The purple poppy pictures on this branch are pretend. Do not merge this branch.

## Problem to fix before the nightly job goes live
The saved baseline for poppy-1-flower is 512 px; the other nine are 256 px. asset_inline_preview with no size returned 256 px, and sync.py enlarges that to match. Result on the real, unchanged poppy: "LINES CHANGED: needs the full drawing", exit 3. That would be a false alarm to Peter the first time he re-saves or recolors that tile.

- Same preview requested with `size: 512`: 0.00% different, exit 0.
- Default-size previews of dogwood-1-flower and poppy-2-line against their 256 px baselines: 0.00% different, exit 0. The other seven were not tested.

Suggested fix (not made here): in README step 4, request the preview at the baseline's own pixel size, and have sync.py stop with a "wrong size" error when the sizes differ instead of resizing.
