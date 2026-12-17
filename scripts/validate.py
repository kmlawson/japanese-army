#!/usr/bin/env python3
"""Usage: validate.py [unit ids...]   Checks data/units/*.json against SCHEMA.md"""
import json, re, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
TH = set("BUR MAL DEI IDC SCH CCH NCH MAN KOR JPN NOR FOR PHI CPA NGS".split())
AR = re.compile(r"^(a\d+|aa\d+|kwantung|korea|taiwan|garrison|nca|cca|ccea|cea|sea|scaa|mongolia|southern|burma|gdc|district|ihq)$")
DT = re.compile(r"^19[34]\d-(0[1-9]|1[0-2])(-[0-3]\d)?$")
EN = dict(kind="division tank guards brigade detachment regiment", cohort="standing wartime37 new39 security late final detached",
          fate="surrendered destroyed demobilised dissolved converted merged")
idx = json.loads((R/"research/index.json").read_text()); pages = {k[:3]+v for k, v in idx.items() if v} | set(idx)
ids = sys.argv[1:] or sorted(p.stem for p in (R/"data/units").glob("*.json")); bad = 0
for i in ids:
    e = []
    try: u = json.loads((R/f"data/units/{i}.json").read_text())
    except Exception as x: print(i, "UNREADABLE", x); bad += 1; continue
    for k in "id name ja kind cohort home ended fate fateNote tag stays regiments commanders summary story sources uncertain".split():
        if k not in u: e.append("missing " + k)
    if u.get("id") != i: e.append("id mismatch")
    for k, v in EN.items():
        if u.get(k) not in v.split(): e.append(f"bad {k}: {u.get(k)}")
    if len(u.get("tag", "")) > 70: e.append("tag too long")
    last = ""
    for s in u.get("stays", []):
        f = s.get("from", "")
        if not DT.match(f): e.append("bad date " + f)
        if f[:7] < last[:7] or (len(f) == len(last) == 10 and f < last): e.append(f"stays out of order {last} > {f}")
        last = f
        if s.get("th") not in TH: e.append(f"bad th {s.get('th')}")
        if not AR.match(str(s.get("army"))): e.append(f"bad army {s.get('army')}")
        if "dep" in s and not DT.match(s["dep"]): e.append("bad dep")
    if not u.get("stays"): e.append("no stays")
    elif last[:7] > u.get("ended", "")[:7]: e.append("last stay after ended")
    if not DT.match(u.get("ended", "")): e.append("bad ended")
    for s in u.get("story", []):
        if not re.match(r"^1[89]\d\d(-\d\d(-\d\d)?)?$", s.get("date", "")): e.append("bad story date " + str(s.get("date")))
        if not s.get("title") or not s.get("text"): e.append("story entry needs title+text")
    for c in u.get("commanders", []):
        if not re.match(r"^1[89]\d\d(-\d\d(-\d\d)?)?$", c.get("from", "")): e.append("bad commander date")
    for s in u.get("sources", []):
        if s.startswith("bk:"):
            if not (R / "research/booktext" / s.split(":")[1]).is_dir(): e.append("unknown book: " + s)
        elif s.startswith("https://"): pass  # a web page (archive record), cited by its address
        elif s not in pages: e.append("source not in cache index: " + s)
    for k in ("splitFrom", "mergeTo"):
        if u.get(k) and not (DT.match(u[k].get("date", "")) and u[k].get("unit")): e.append("bad " + k)
    if e: bad += 1; print(i, "; ".join(e))
print(f"{len(ids)} checked, {bad} with problems"); sys.exit(bool(bad))
