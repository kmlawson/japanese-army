# Army / army-group files: data/armies/<id>.json
{
 "id":"a15","name":"15th Army","ja":"第15軍","callsign":null|"…",
 "level":"general" (China Exp. Army, Southern Exp. Army Group, Kwantung Army) | "area" | "army" | "district",
 "theatre":"BUR",                       // main theatre code
 "hq":"Bangkok → Rangoon → Maymyo",
 "hqs":[{"from":"1941-11","place":"Bangkok","approx":true,"note":"… [[bk:…]]"},{"from":"1942-06","place":null,"note":"No source used places it."}],  // headquarters stations for the map; place is one gazetteer name; null = period no source places (draws nothing); approx when the date comes only from a snapshot map or table; see research/survey/HQ.md
 "periods":[{"from":"1941-11-06","to":"1945-08"}],   // activation(s) within 1937-45; more than one if re-raised
 "parents":[{"from":"1941-11-06","army":"southern"}, …],   // superior HQ over time, ids as in SCHEMA.md
 "commanders":[{"name":"Iida Shojiro","ja":"飯田祥二郎","from":"1941-11-05"}],   // surname first; include chiefs of staff only in prose if notable
 "tag":"≤ 70 chars",
 "summary":"3-5 sentences, own words: purpose, main campaigns, fate",
 "story":[{"date":"1942-03-08","title":"…","text":"1-3 sentences"}],   // 5-12 entries for major HQs, 3-5 for minor
 "orbat":[{"date":"1941-12","title":"Invasion of Burma","items":["33rd Division","55th Division (less South Seas Detachment)"]}],  // 1-4 dated snapshots, only where sources support them
 "strengthNote":null|"…",
 "sources":["ja:第15軍 (日本軍)","en:Fifteenth Army (Japan)"],
 "uncertain":[]
}
