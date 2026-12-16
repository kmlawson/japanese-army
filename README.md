# Fronts and Formations: The Imperial Japanese Army
Open `site/index.html`. No build tools or server needed to read it.

After editing data: `python3 scripts/validate.py && node scripts/build.js`. Cross-check notes go to `research/build-warnings.txt`.

| Page | Data | Code |
|---|---|---|
| Flow chart, units, armies, campaigns | `data/units`, `data/armies`, `data/events.js`, `data/events-more.js` (longer event notes), `data/bundles.js`; schema in `data/SCHEMA.md` | `site/app.js`, `site/pages.js` |
| Map (`#map`, `#map-YYYY-MM-DD`, `#map-ev-ID`, `#map-u-ID`; the address also keeps `?s=` selection, `v=` view, `tr=` trails, `c=` colours, `th`/`ar`/`k`/`fa` filters, `cmp=` compare date, `fo=` follow, `dn=1` concentration, `off=` hidden layers) | `data/gazetteer.js` (places), `data/evloc.js`, `data/territory.js`, `data/history.js` (cards 1868-1936); outlines from `scripts/build_map.py` | `site/map.js` |
| Map: other forces (brigades, garrison units, late divisions) | `data/forces/*.json`, see `data/forces/README.md` | `site/map.js` |
| Navy ground forces (`#navy`, `#navy-ID`; on the map in navy blue) | `data/navy/*.json`: forces format with `kind: "navy"`, `nk`, `summary`, `strength`, `commanders`, `with`, `events` | `site/navy.js`, `site/map.js` |
| Map before 1937 | `data/early.js`: each division's stops 1871-1936 and main detachments, `~` marks an estimated date | `site/map.js` |
| Battles (`#battle-ID`, `#battle-ID~PHASE`) | `data/battles/*.json`; coastlines from `scripts/build_battlemaps.py` | `site/battles.js` |
| More forces (`#list-ID`) | `data/lists/*.json` | `site/battles.js` |
| Book notes (`#notes`, also on unit and army pages) | `research/notes/*.jsonl`, checked by `scripts/check_notes.py` | `site/battles.js` |
| Unit types, example boxes (`EX`) | in the code | `site/sizes.js` |

`data/books-patch.js` adds strengths and disagreements from the books to units and armies without touching the Wikipedia-based files.

Sources look like `ja:Title`, `en:Title` or `bk:SLUG:PAGE`. Pages for Ness are PDF pages.

`scripts/fetch_wiki.py <titles.json>` fetches Wikipedia one request at a time with 8 s pauses and skips cached pages. Map outlines come from froginawell.net (`research/froginawell`) and OpenStreetMap (`research/osm`, ODbL).
