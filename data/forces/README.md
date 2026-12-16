# Other forces (map only)
Brigades, regiments, garrison and guard units, and the divisions raised in 1944-45, drawn on the map as small markers.
They are not on the flow chart (late divisions appear there as counts in data/bundles.js). One file per group:
{"group","forces":[{"id":"f-...","name","ja","sh","kind":"imb|iib|imr|amph|exp|border|garrison|latediv","army",
 "rows":[["date ('~' = estimate)","place",lon,lat,"note",approx?]], "end","fate","into","weak":[[from,to,why]],"note","src","uncertain","approx"}]}
A row whose 6th field is true, or a force whose notes say its headquarters town is not in the sources (or "approx": true),
is drawn hollow. "into" names the unit or force it became. Checked by scripts/build.js.
