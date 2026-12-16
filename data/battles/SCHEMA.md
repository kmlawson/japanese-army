# Battle pages: data/battles/<id>.json
Model to copy: guadalcanal.json. All text in plain American English, own wording, short sentences, no em dashes used as asides, no purple prose. Japanese names family name first, no macrons.
{
 "id","title","ja" (Japanese name of the battle),"from","to" (YYYY-MM-DD),"place",
 "events":[ids in data/events.js], 
 "lead": 2-4 sentences: what happened, who, why it matters,
 "why":[paragraphs on why the army was there and what each side wanted],
 "facts":[{"label","value","src":[...]}]   4-8 headline figures,
 "maps":[{"key" (see list below),"title",
    "labels":[{"n":"Henderson Field","at":[lon,lat],"k":"air|town|hill|point|sea|beach","side":"l|r|t|b"}],
    "moves":[{"p":[phase index,...],"side":"jp|us","kind":"attack|move|line|sea","pts":[[lon,lat],...],"label":"Ichiki"}]}],
       moves appear when their phase is selected. kind line = a front or defended line (no arrowhead); sea = by ship or barge; "at":[lon,lat] on a phase marks its place.
 "phases":[{"from","to","title","text","units":[ids in data/units],"at":[lon,lat],"src":[...]}]   6-12, chronological, 60-140 words each, concrete: units, numbers, commanders, hours,
 "forces":[{"unit": id or null,"name","role","strength","commander","fate","src":[...]}]   every formation that fought, army first; naval landing troops only where they fought ashore; the Allied side in 1-4 rows with "side":"us",
 "sections":[{"title","text":[paragraphs],"src":[...]}]   2-5 sections: supply and hunger, defence works, civilians, war crimes, where the survivors went next...,
 "people":[{"name","ja","who","src":[...]}]   3-8,
 "differ":[ "one sentence each: where sources disagree, with both figures and who says which" ],
 "sources":[...]
}
Sources: "ja:Article title", "en:Article title", "bk:<book slug>:<printed page>" (for ness-1 and ness-2, which have no printed numbers, give the PDF page). Every phase, fact, force row and section needs at least one. Use only what the cited source says; nothing from memory except map coordinates, which are approximate. Where figures differ choose one, say whose it is, and list the conflict under differ.
Map keys and extents [west, north, east, south]: guadalcanal [159.5,-9.0,160.55,-9.75], lunga [159.84,-9.37,160.14,-9.52], gilberts [172.6,3.4,173.3,0.9] , betio [172.91,1.37,172.965,1.335], iwojima [141.27,24.82,141.37,24.74], okinawa [127.55,26.9,128.35,26.05], southokinawa [127.6,26.36,127.9,26.06], philippines [116.8,19.6,127.2,4.8], leyte [124.1,11.7,125.35,9.95], luzon [119.6,18.8,122.6,13.4], manilabay [120.3,14.9,121.2,14.2], malaya [99.5,7.2,104.6,1.1], singapore [103.55,1.5,104.1,1.2], papua [145.6,-5.9,150.9,-10.9], buna [147.95,-8.55,148.45,-8.85], solomons [154.5,-5.0,159.5,-9.0], newgeorgia [156.9,-7.95,157.75,-8.45], bougainville [154.6,-5.1,156.0,-7.0], attu [172.75,53.05,173.95,52.7] (coarse outline), marshalls [161.5,12.0,172.5,4.5] (includes Eniwetok), aleutians [172.4,53.3,178.2,51.5] (Attu to Kiska, coarse), kwajalein [167.2,9.5,167.85,8.65], marianas [144.4,15.4,146.0,13.1], saipan [145.6,15.32,145.85,14.9], guam [144.6,13.7,145.0,13.2], palau [134.05,7.8,134.75,6.85], peleliu [134.18,7.08,134.3,6.96] (coarse outline), imphal [93.0,26.3,95.6,23.2] (inland: coast and borders only; use labels for towns, hills and roads). Inland maps (land with province and country borders, the Yangtze and Yellow River drawn; give towns, rivers and hills as labels): shanghai [118.4,32.6,122.2,30.4], xuzhou [114.5,36.0,119.8,32.4], wuhan [112.0,32.0,117.8,28.5], changsha [111.6,29.9,114.2,27.2], ichigo [105.5,36.0,117.0,21.5], mukden [121.5,43.2,125.5,40.5], nomonhan [117.4,48.4,119.4,47.1], manchuria45 [113.0,54.0,136.0,37.5], burma42 [92.0,27.5,101.5,13.5], arakan [91.9,21.6,93.6,19.6], northburma [95.5,27.6,99.3,23.6], meiktila [94.3,22.6,97.0,19.8]. Coastal, no borders or rivers drawn: changkufeng [130.3,42.62,130.9,42.28].
Optional "group": islands | philippines | burma | china | manchuria (the sub-page of #battles it belongs to).
