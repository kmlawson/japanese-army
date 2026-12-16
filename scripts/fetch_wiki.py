#!/usr/bin/env python3
"""Polite, single-threaded, cached wikitext fetcher. One request at a time,
up to 8 titles per request, 8s pause between requests. Re-running skips cached pages."""
import json, sys, time, urllib.parse, urllib.request, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent / "research"
PAUSE, BATCH = 8, 8
UA = "unit-history-timeline/1.0 (low-rate personal research script)"
def safe(t): return re.sub(r'[/\\:]', '_', t)
def call(lang, titles):
    q = dict(action="query", prop="revisions", rvprop="content", rvslots="main",
             format="json", formatversion="2", redirects="1", maxlag="5", titles="|".join(titles))
    req = urllib.request.Request(f"https://{lang}.wikipedia.org/w/api.php",
        data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=60))
            if "error" not in d: return d
            print("api error", d["error"].get("code"))
        except Exception as e: print("error", e)
        time.sleep(30 * (attempt + 1))
    raise SystemExit("giving up")
idxf = ROOT / "index.json"
idx = json.loads(idxf.read_text()) if idxf.exists() else {}
want = json.loads(pathlib.Path(sys.argv[1]).read_text())
for lang, titles in want.items():
    todo = [t for t in dict.fromkeys(titles) if f"{lang}:{t}" not in idx]
    for i in range(0, len(todo), BATCH):
        b = todo[i:i+BATCH]; d = call(lang, b)["query"]
        m = {t: t for t in b}
        for k in ("normalized", "redirects"):
            for r in d.get(k, []):
                for t in m:
                    if m[t] == r["from"]: m[t] = r["to"]
        pages = {p["title"]: p for p in d["pages"]}
        for t, final in m.items():
            p = pages.get(final, {})
            if "revisions" in p:
                (ROOT/"cache"/lang/(safe(final)+".txt")).write_text(p["revisions"][0]["slots"]["main"]["content"])
                idx[f"{lang}:{t}"] = final
            else: idx[f"{lang}:{t}"] = None; print("MISSING", lang, t, flush=True)
        idxf.write_text(json.dumps(idx, ensure_ascii=False, indent=0))
        print(lang, i+len(b), "/", len(todo), flush=True); time.sleep(PAUSE)
