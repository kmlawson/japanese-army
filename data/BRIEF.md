# Extraction brief (read data/SCHEMA.md first)
We are building a visual history of how Imperial Japanese Army divisions moved between theatres, 1937-45. Ribbons flow down a timeline
from theatre to theatre, driven by each unit's `stays`; each unit also gets a sub-page. `stays` is the most important field: it must be a
complete, correct itinerary. The sub-page prose is second.

Evidence: cached Wikipedia wikitext in research/cache/en/ and research/cache/ja/ (filenames = page titles; research/index.json maps requested
title → final title). JA names: "第18師団 (日本軍).txt", "歩兵第41連隊.txt", "第14軍 (日本軍).txt" (sometimes 第14方面軍). Read BOTH languages for every unit.
Do NOT make any web request (Wikipedia is rate-limited for this project); work only from the cache, grepping other cached pages (armies, battles, regiments)
to fill gaps. General knowledge may fill a gap only if you say so in `uncertain`.

Tips: 大陸命/編入/転用/隷下 entries give higher-command changes. Omit trivial assignments under ~3 weeks unless they are a real move. Don't make two
stays for a pure army renaming. Mobilisation dates are not arrival dates: use the arrival/landing date for `from` in the new theatre when known, with `dep` for departure if transit took over a month.
Where only PART of a division moved (e.g. some regiments), keep the division in its main location and describe the part in note/story.
Keep `note` to one or two short sentences. JSON must be valid UTF-8, files written directly to data/units/ (or data/armies/).
Only write your assigned ids. Do not touch scripts/ or other files. Finish by running the validator on your ids.
Final reply: under 200 words: ids written, and the most important conflicts or doubts.
