# Website state — thehandmadetile.com

Last updated: Dec 31, 2026. Start here for any website work.

## Where things are
- **Live site:** a "coming soon" page only (branch `main`, since Nov 24, 2026). Netlify deploys `main` by itself.
- **The new site:** branch **`redesign`**. Not live. **Work only here. Never touch `main` until Peter says to go live.**
- **Private preview Peter looks at:** Claude artifact 95fe2cd5-5d0f-44bc-95a8-5cdf33afaf3b. After a change, push to `redesign`, then update the preview with only the files that changed.
- **Approved wording:** Claude Project "The App Suite", doc `claude/website-copy.md`. Don't change words without Peter's OK.
- **Adobe drawings to website pictures:** `_sync/README.md`.
- Other things kept in `_sync` (drawings, cutting files) are not part of the site. Leave `_sync` out when going live.

## Pages built
- Home. Hero: "Handmade Tile", a still photo for now, at the page width with no frame.
- Nine designs: Geometric, Circle Rose, Thistle, Leaf & Flower, Poppy, Three Flowers, Dogwood, Vienna Leaf, Compass Flower (added Dec 31, 2026 as a placeholder; Peter approved the wording; pictures come from `_sync/dado-drawing/compass-flower/pictures.py`). Each page shows the tile, then its own walls and field tile.
- Every design page has "Similar dados" under its walls and "Similar tiles" at the foot of the page: three others each, each a link, and not the ones the visitor has already seen or opened until the new ones run out (Peter's idea, Dec 31, 2026). Both lists are at the end of `js/site.js`; for a new design add a line to each and the small pictures.
- Each "Enquire" button starts the contact message with what the visitor was looking at, using `?about=` in the link.
- Every dado has a parts list, "What you need for 10 feet of wall" (Peter's OK, Dec 31, 2026). Change rows only in `_sync/dado_parts.py` and run it; it updates both pages and the height.
- Peter's rule (Dec 31, 2026): every tile page has the same layout; no section on one tile that the others don't have. Bathroom section was taken off Thistle; add bathrooms to every page at once, when he has real photos. Beside the tile: one big dado, no Enquire button there.
- Geometric dado, to come back to (Peter, Dec 31, 2026): he finds the amber and green jarring and wants the dado built on the slate blue and rust brown tile (handmade-geometric-relief-tile-blue-green-rust.jpg). Three drafts in `_sync/dado-drawing/geometric-slate/`; he loves number 1, all one glaze, but thinks plain subway straight under the band is not right for this tile yet. Site left as it is until he says.
- Order on a tile page (Peter, Dec 31, 2026): tile, big dado, Similar dados, kitchen, Similar kitchens, field tile, Similar tiles. Pictures: `_sync/rooms.py`. All nine tiles have a kitchen.
- Field tile, Dados & Wall Panels, Kitchens, Thank you.

## Not done
1. Real photographs of tiles and panels. Most wall pictures are drawings. Counts are in the project's `claude/TO-DO-LIST.md`, item 2.
2. A calm, slow opening shot to replace the hero still, and a narrated "how our tiles are made" video. Peter shoots both.
3. Photograph both roses together with room for words; check the celadon color on screen against the tile.
4. Lettering: Harrington was tried and Peter wasn't sure. He is looking for 1800s lettering.
5. Three Flowers leaf tile: version B shown for now; not settled.
6. Vienna Leaf: a working name.
7. Test the contact form before going live.

## Before going live
- The words about thick, clear relief glazes (home page, first paragraph, and the Circle Rose page) must be true, or be changed.
- Peter approves the first paragraph's final wording.
- Don't use the Alamy photo of the blue flower tile.
