# Fronts and Formations: The Imperial Japanese Army, 1871–1945

A static site (`site/`) about the army's formations, with Chinese, Allied and Soviet layers, territory and battles on a timed map. Every fact is cited. Published at https://kmlawson.github.io/japanese-army/ from https://github.com/kmlawson/japanese-army.

Keep this file current. When the user sets a rule or we settle a process, add it here in the same session.

## Hard rules
- **Accuracy first.** Do what can be accurately done and say plainly what can't. Every station, date and fact in a reader-facing pane carries its own citation (`[[bk:slug:page]]`, `[[en:Article]]`, `[[ja:記事]]`). Be skeptical of Hata. When sources conflict, make a best call and leave a note naming both sides; don't ask.
- **No working wording** in reader-facing text: no "cached", "the file", "OCR", "dossier", "task brief", "as drawn in the froginawell map" and the like. Credits belong in the map key and on the Sources page only.
- **Publication info** for books must come from the title page and its verso (render the page image); never from memory.
- **Coordinates** come from `scripts/tools/gaz.py` (GeoNames) or `data/gazetteer.js`, never from memory: `python3 scripts/tools/gaz.py "Name" --cc CN,KP,KR,RU,MN,JP --near LON,LAT`.
- **Web**: subagents make no web requests. Wikipedia and Wikimedia only through `scripts/fetch_wiki.py` (one request at a time, 8 s apart). Other sites: one request at a time, at least 6 s apart. Never send the user's email or name anywhere.
- **Disk**: stay inside this folder and `/Users/kml/shell/japanese-empire/japanese-empire-student-map` (the froginawell map, source of territory, rivers, cities and provinces). Ask before going wider.
- **Map**: don't change the map's look or behaviour beyond what was asked. Never patch the 1942 occupation outline with pockets. Don't draw Ichi-go territory as occupied.
- **Git**: commit and push only when asked. Publishing = push to `main` (Pages deploys `site/`). No claude.ai artifacts. Commit messages end with the Co-Authored-By and Claude-Session lines from the session's system reminder.
- Kept out of git: `research/books`, `research/booktext`, `research/maps`, `research/cache`, `research/notes`, `research/hyperwar-monos`, `research/survey/`, `research/geonames/`. `research/timeline/` stays untracked.

## Build
```
python3 scripts/build_map.py          # after changing map shapes (writes site/mapdata.js)
python3 scripts/build_settlements.py  # after changing data/gazetteer.js or the froginawell city list
python3 scripts/build_allied.py && python3 scripts/extract_under.py   # after an Allied command-link (acm) patch
python3 scripts/validate.py && node scripts/build.js                  # after any data change
```
A clean build prints "134 checked, 0 with problems" and "25 warnings". `site/*.js` edits need no build; check them with `node --check`.

## Testing in a browser
A server runs in `site/` on http://localhost:8765. Use headless Chrome:
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --window-size=1600,1000 --virtual-time-budget=9000 --screenshot=<scratch>/x.png "http://localhost:8765/index.html#map-1940-06-01?v=x,y,w&on=..."`
To read state, copy `index.html` to `site/zz-t.html` with an injected script (build it in Python, not sed) that sets `data-zz` on `<body>`, then `--dump-dom | grep data-zz`. **Delete `site/zz-t.html` afterwards.** Crop with `sips -c H W --cropOffset Y X`. Map URL: `v=x,y,w` (w 700–34000); `on=` forces,navy,allies,settle,prov,pprov; `off=` units,cards,pulse,hq; `s=u:id|cu:id|pv:Name|pp:Name|ev:id`.

## Books
- PDFs and epubs in `research/books/`; text per page in `research/booktext/<slug>/pNNNN.txt` (PDF page numbers), with `_pages.tsv` (PDF page → printed page, `?` = inferred) and `_README.md` (full publication info from the title page and verso, method, quality, page mapping). Slugs are listed in `research/booktext/map.tsv`. Site citations use **printed** pages, except books with no printed numbers (Guo: PDF page).
- Citations need an entry in `BK` and `BIB` in `site/app.js`.
- Extraction tools (build into the scratchpad with `swiftc -O`): `scripts/pdftext.swift` (`info`, `layer` for text-layer PDFs, `ocr`, `png` to render a page) and `scripts/vocr.swift` (Apple Vision document OCR, for vertical Japanese and Chinese: `OCR_LANG=ja-JP vocr <pdf> <outdir> [first last]`; skips pages already done). Output folders must exist first. Re-OCR near-empty text-layer pages with Apple Vision (`OCR_LANG=en-US`).
- `scripts/tools/`: `gaz.py`, `crop.swift` (crop a page region to PNG), `cocr.swift` (OCR a region), `render.swift`, `hi.swift`, page-map helpers.
- **Complex tables, orders of battle and timelines**: an agent must render the page image and read it with vision; don't trust extracted text for them.
- Source ranks and decision rules for using notes: `research/survey/RULES.md`.

## Notes survey (ongoing program)
Reading notes are in `research/notes`; per-entity dossiers in `research/survey/dossiers`. Proposing agents follow `research/survey/PROPOSE.md` and write `research/survey/patches/<batch>.json`; checkers write verdicts; apply with `python3 scripts/survey_apply.py <patch>`. Program: echelons, HQ flags and command lines done; area-army boundaries skipped; regiment rosters (pilot applied; fixes then scale-up pending); Allied command links done. Next: resume the survey from the home islands (split the district page; targeted HQ searches for a12, a15, a11).

## Map conventions (from the user)
- Allied units in blue boxes; Allied fronts, armies and corps as dark-blue flags. Communist HQs (8RA, N4A, Yan'an) as red flags when both the Chinese forces and Headquarters layers are on (plain Chinese tags when Headquarters is off). Chinese forces and Chinese War Areas are separate layers.
- Layer defaults: units, headquarters and event boxes on; independent units, navy, other Allied, Chinese, late Japan divisions, settlements and province layers off; trails last month.
- Province borders show only when their layer is on; clicking a province opens its pane either way.
- Manchukuo is one shape (no province lines). The Yellow River follows its old course before 9 June 1938 and the flood course after.
- Search (global and map Find) matches the labels shown on the map (80A, 11A, 8RA).

## Current work: reading round 7 (started 16 Dec 2026)
Ten new books, lighter plan (43 agents, waves of at most 9, background general-purpose agents; brief research/notes/NEWBOOKS7.md; note files numbered from 173):
- Wave 1 (running): 173-176 senshi-004 a-d (PDF 16-93, 94-171, 172-249, 250-326); 177-180 senshi-016 a-d (16-85, 86-155, 156-224, 225-293); 181 dorn-a (1-180).
- Wave 2: senshi-030 x4 (body PDF 20-367), senshi-005 x4 (18-333), dorn-b (181-372).
- Wave 3: senshi-015 x4 (16-355), senshi-025 x4 (20-338), dorn-c (373-528).
- Wave 4: romanus-mission x2, romanus-command x2, romanus-cbi x2 (skim US supply/politics), plus image readers for senshi-004, -016, -030.
- Wave 5: image readers for senshi-005, -015, -025, the three Romanus volumes and Dorn (maps, OOB tables, fold-outs; start from each book's "Garbled or unreadable" lists).
After each wave: run scripts/check_notes.py on every file, then scripts/assemble_notes.py. Then return to the notes survey (with the new notes), from the home islands.
