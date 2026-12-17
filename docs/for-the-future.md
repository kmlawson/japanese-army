# For the future

Tasks set aside for later, with what is known so far.

## Philippine anti-guerrilla sweeps (orange "sweep" events)
The round 9 books give 20-30 dated sweeps with places, but none names a Japanese unit (the sources see them from the guerrilla side). The Japanese official Philippine volumes (比島攻略作戦, 捷号陸軍作戦) would be needed to name the units. Strongest candidates:
- Panay: three drives, July 1943 to February 1944 (Villanueva pp. 90-92; notes 306-villanueva-c).
- Mount Arayat against the Huks: March 1943, 5,000 men, ten days (Villanueva p. 88; notes 305-villanueva-b).
- Rizal against Marking: from 18 April 1943, three weeks (Villanueva pp. 87-88; notes 305-villanueva-b).
- Visayas punitive expedition: November-December 1942 (Hartendorp vol. 1 p. 515; notes 275-h1-rule2).
- Cebu: May 1943 (Hartendorp vol. 1 pp. 515-516), and again after the Koga papers were taken in April 1944 (Villanueva pp. 94-96).
- North Luzon after the Itogon raid: October-December 1942 (Villanueva pp. 23-24; notes 304-villanueva-a).
Each reader's .md in research/notes lists its sweeps (dates | area | Japanese units | page). Done 17 Dec: nine are drawn as orange sweep events with no units (data/events.js, kind 'sweep'). Still to do: name the Japanese units when a Japanese source becomes available.

## Notes survey: the home islands
The notes survey (proposing and checking agents, research/survey/PROPOSE.md and CHECK.md) has covered Southeast Asia, China and the Philippines. Still to do: the home islands. Steps: split the oversized home-district page; targeted searches for the headquarters stations of the 12th, 15th and 11th Area Armies (aa12, aa15, aa11), which have few sourced headquarters; then the usual dossier batches for the home-island armies and divisions (rebuild the dossiers first with python3 scripts/survey_prep.py).

## Second survey pass on the round 7-8 notes (paused 17 Dec 2026)
What it is: a second notes-survey pass over the notes from Senshi 4, 5, 15, 16, 25, 30, Romanus, Dorn, Kangzhan, 戚厚杰, 呂芳上 and 劉鳳翰, which the first survey (16 Dec) never saw. Dossiers holding only those notes are in research/survey/dossiers-r78/ (large ones split by date as .pN); the batch lists are research/survey/batches-r78/r78-01..34.txt. Proposer prompts were built from the brief in the scratchpad (r78propose.txt: PROPOSE.md + RULES.md + DECISIONS.md, set/append only because batches share files); checkers follow CHECK.md (scratchpad r78check.txt). The scratchpad may be gone by next week: rebuild the prompts from those two descriptions.

Done: r78-01 to r78-27 checked and applied (17 Dec; 21 and 23-27 by text-only checkers with almost no page images, to save quota: their verdicts rest on the book text and notes).

After the running agents wrap up, still to review:
- Not started: r78-28 to r78-34 (Chinese units, c-* ids; the last few War Areas).
- One extra batch for the notes the first batches deferred because Romanus, Dorn and Kangzhan had no bibliography entry yet (they have one now): search research/survey/patches/r78-0*.json and r78-1[0-2].json ledgers for "deferred" lines naming romanus-, dorn-sino or ness-kangzhan.
- Checker tip: in research/booktext/senshi-015/_pages.tsv the contents pages repeat body page numbers (printed 12 and 18 resolve first to p0009 and p0012; the body pages are p0017 and p0020); spreads read right to left, so the left image page is the higher printed number.
- Rejected changes worth re-proposing: r78-10 #38 (Kohima withdrawal dates are on Senshi 15 printed pp.560-577, not p.457).
- Conflicts the batches recorded as "uncertain" and left for a decision (look in each batch's final report or the unit pages' uncertain lists): d104 Komoda start (Senshi 30: Jan 1940; Hata: 2 Dec 1940); 114th-118th Divisions' completion (Senshi 4: 10 July 1944; Senshi 50: 10-15 Aug); gd2's return home in 1942-43 against its Medan garrison stay; d27 under the 12th Army until 11 May 1944 against its stay under the 11th Army from 16 April; 11th Army's final station (Hata Quanxian, Liu Nanchang, He Jiujiang). Settled: f-imb72 follows December 1944 with the Senshi 25 pp.480/529 conflict noted; d63 still says the 9th IIB attacked Luoyang, against Senshi 4 pp.487-489.
- Chinese id clean-up (from r78-23 and r78-25): c-a22y and c-a22yl duplicate Gao Shuangcheng's 22nd Army (formed July 1938 per 戚厚杰, rows start Jan 1938); c-a46 mixes two armies; c-a66 and c-a67 each stand for several armies. In scripts/build.js a bare `parent` in a later file is dropped when an earlier file of the same id has `parents` (c-a31 lost c-ag16 that way): merge rather than drop.
- Romanised given names: r78 batches romanised some given names that the sources print only in kanji (e.g. Noji Kahei, Matsunoo Katsuaki, Omoto Kimio, Kawada Tsuchitaro, Aida Shunji, Nagamine Kiichi), which DECISIONS.md discourages: check them against Hata or another source that prints readings.
- Map places still missing from the gazetteer (stays name them in text only): Fangxia, Mong Yu, Hlaingdet, Pinwe, Pinlebu, Wuntho, Thaungdut, Kasom, Sangshak, Hsumhsai, Humine, Kangaw, Tamandu, Waloe.

Other tasks not started: the home-islands survey (above); the 57 open follow-ups in research/survey/FOLLOWUPS.md; about 209 unused 戚厚杰 parent records (children not on the site, or ambiguous).

- c-d36 (36th Division) in 1944: Salween crossing, Shweli valley and Tengchong rows (May–4 Aug, nra-central-3738) overlap the Longling row from 10 June (battles-burma); the build trims them. The r78-27 checker found Romanus p.435 does not date the Longling start; find a source that does.
