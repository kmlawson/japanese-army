# How the site's research is done: books, reading notes, and the notes survey

The site's facts come from books, in three stages:

1. Each book's text is extracted.
2. Reading agents work through the text and write cited notes.
3. A survey turns the notes into checked changes to `data/`.

Every stage leaves files behind, so any change on the site can be traced back to a page of a book.

Most of the working files are kept out of git: `research/books`, `research/booktext`, `research/notes` and `research/survey`. This document and the scripts are in git.

## 1. Books and their text

**Where things live**
- The PDFs and epubs are in `research/books/`.
- Each book has a short id (a "slug", such as `senshi-016` or `dorn-sino`). Slugs are listed in `research/booktext/map.tsv`.
- Text goes in `research/booktext/<slug>/pNNNN.txt`, one file per PDF page.

**Extracting the text**
- PDFs with a text layer: `scripts/pdftext.swift layer`.
- Scans without a text layer, and pages where the layer is nearly empty: Apple Vision OCR. Use `scripts/vocr.swift` with `OCR_LANG=ja-JP` for vertical Japanese and Chinese, and `OCR_LANG=en-US` for English.

**Two files each book needs**
- `_pages.tsv` maps PDF pages to printed pages. A `?` marks an inferred page.
  - Senshi Sosho scans are two-page spreads. Each PDF page holds two printed pages, so their printed numbers come out as 2 × PDF page − k.
- `_README.md` gives the full publication details, the extraction method, the quality of the text, and the page mapping.
  - Publication details are always read from the title page and its verso (or the colophon), rendered as an image, never from memory.
  - If the scan has no colophon, the README says where the date came from.

**Citing books**
- Citations use printed pages, as `[[bk:slug:page]]`.
- The only exceptions are books with no printed numbers, which are cited by PDF page.
- Every cited book needs an entry in `BK` and `BIB` in `site/app.js`.

## 2. Reading: notes from each book

**Planning a round**
- A long book is split into ranges of about 70–90 PDF pages (Senshi spreads) or 150–200 pages (English). Each range goes to one reading agent.
- Each round has a brief in `research/notes/`:
  - `BRIEF.md`: the note format and what to look for.
  - `DEEPEN2.md`: maps, tables, correction notes and the crop tool.
  - `NEWBOOKS5.md`: image tools, the garbled-text list and navy scope.
  - Round-specific briefs, the latest `NEWBOOKS7.md`: the books in that round and what matters in them.
- Agents run in the background in waves of at most nine. When one finishes, the next range starts.
- Readers make no web requests and change nothing under `data/` or `site/`.

**What each reader writes**
- `research/notes/<NNN>-<book>-<part>.jsonl`: one note per line.
  - The fields: book, PDF page and printed page, category, dates, place, the site ids of the units and armies involved, the note in the reader's own words, an optional quote, confidence, and how the note relates to the site (`new`, `adds`, `confirms` or `conflicts`).
- `research/notes/<NNN>-<book>-<part>.md`: a one-page summary.
  - It records how the reader checked the page mapping and what they skimmed.
  - It ends with "## Garbled or unreadable", which lists the passages the text could not give reliably.

**Rules for readers**
- Tables, orders of battle, lists of commanders, charts and timelines are read from the rendered page image, never from the extracted text, which scrambles columns and digits. The note's `read` field says so.
- A note that corrects an earlier note says which one, so the survey can mark the older note superseded.

**Image readers**
- After the text readers, image readers take each book's maps, plates and fold-out tables, and the passages on the garbled lists.
- `research/notes/IMAGE-FOLLOWUP.md` collects what is still to be read.

**After each wave**
1. `python3 scripts/check_notes.py research/notes/<file>.jsonl` checks every file: the JSON, the required fields, that the pages exist, and that the ids are known.
2. `python3 scripts/assemble_notes.py` gathers all notes into `research/notes/_assembled/`. That folder holds:
   - all notes with stable ids;
   - the notes grouped by entity;
   - lists of the conflicts, corrections, territory notes and battle notes;
   - coverage per book (which pages were read);
   - all the readers' summaries.
3. `node scripts/build.js` also writes `site/notes.js`, the book notes shown on the site's unit and army pages.
   - It leaves out conflict notes and any note whose wording is about the work rather than the history.

## 3. The notes survey: from notes to site changes

The survey's rules are in `research/survey/RULES.md`. Decisions made during the survey, which override those rules, are in `research/survey/DECISIONS.md`.

**Preparation**
- `python3 scripts/survey_prep.py` tags every note with:
  - canonical site ids;
  - a source rank;
  - how it was read (`image`, `text` or `text-poor`);
  - which later notes correct it.
- It writes `research/survey/notes.jsonl`, one dossier per site entity (`dossiers/<id>.md`), an index, and a ledger.

**Source ranks**

| Rank | Sources |
|---|---|
| A | Official histories: Senshi Sosho, the MacArthur Reports, He Yingqin |
| B | Reference works: Hata, Ness, Hsu and Chang, the PRC atlas |
| C | Scholarly histories |
| D | General surveys, and Wikipedia |

The US Army official histories are rank A for US and Chinese forces under US command, and C for the Japanese side.

Leland Ness is rank B, but when a Japanese- or Chinese-language source contradicts him, the Japanese or Chinese source wins: Ness does not appear to cite any Japanese or Chinese sources.

**Decision rules (summary)**
- **Changing a value.** A station, date, commander or figure changes only on a rank A source, or on two independent lower-ranked sources that agree. Otherwise the disagreement goes on the entity's "uncertain" list, naming both sides.
- **Adding a fact.** A new fact may be added on one rank A–C source.
- **Silence.** A source that is silent on something is never evidence against it.
- **Superseded notes.** A superseded note is never used; the note that corrects it is used instead.
- **Events.** Order, departure, arrival and formation dates are different facts.
- **Coordinates.** They come from `scripts/tools/gaz.py` or `data/gazetteer.js`, never from memory.

**Proposing, checking, applying**
1. **Proposing.** Agents follow `research/survey/PROPOSE.md`. They read the entity's site file and every note in its dossier, then write `research/survey/patches/<batch>.json`.
   - Each change carries the `old` value, the `new` value, a reason, the note ids it relies on, and the citations.
   - A ledger line accounts for every note: `used`, `rejected`, `deferred` or `nochange`.
   - `survey_apply.py --dry --self` tests the patch.
2. **Checking.** A separate checking agent follows `research/survey/CHECK.md`. It sees only the patch and the sources, not the proposer's reasoning.
   - It reads the cited page (the image, for any deciding number from a text-poor note).
   - It writes a verdict for each change in `research/survey/verdicts/<batch>.json`: `ok`, `fix`, `reject`, or `uncertain`.
3. **Applying.** `python3 scripts/survey_apply.py research/survey/patches/<batch>.json` applies the approved and fixed changes.
   - A change is refused if the file no longer holds the expected `old` value.
   - Applied batches are logged in `research/survey/applied.log`.
4. **Build and check.** `python3 scripts/validate.py && node scripts/build.js`. A clean build reports "134 checked, 0 with problems".

**Program so far**
- Done: echelons, headquarters flags, command lines and Allied command links.
- Done: regiment rosters for all 101 divisions (17 Dec 2026). Fourteen proposing agents (research/survey/ROSTER.md) each took about seven divisions; checkers read Hata's tables, the TM-E depot tables and orders of battle on page images and fixed about 60 entries (dates taken from snapshots or commanders' appointments, wrong pages, working wording). Every `from` that comes from a division's raising date is marked approx and says so.
- Skipped: area-army boundaries.
- Still to do: the survey resumes from the home islands, using the notes from the latest reading round.

## Where to look

| What | Where |
|---|---|
| Project rules and build steps | `CLAUDE.md` |
| Book text, page maps, publication details | `research/booktext/<slug>/` |
| Reader briefs | `research/notes/BRIEF.md`, `DEEPEN2.md`, `NEWBOOKS*.md` |
| Notes | `research/notes/<NNN>-*.jsonl` and `.md` |
| Assembled evidence | `research/notes/_assembled/` |
| Survey rules, briefs, decisions | `research/survey/RULES.md`, `PROPOSE.md`, `CHECK.md`, `DECISIONS.md` |
| Patches, verdicts, log | `research/survey/patches/`, `verdicts/`, `applied.log` |
| Scripts | `scripts/check_notes.py`, `assemble_notes.py`, `survey_prep.py`, `survey_apply.py`, `scripts/tools/` |
