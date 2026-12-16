"""Make site/battlemaps.js: coastlines for the battle pages.
Islands from the froginawell.net map (fine layer where it has one); Betio and Iwo Jima from OpenStreetMap (today's shoreline).
Run: python3 -I scripts/build_battlemaps.py"""
import json, math, re
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
R = 1145.91559
merc = lambda d: math.log(math.tan(math.pi / 4 + d * math.pi / 360))
BOX = {"guadalcanal": [159.5, -9.0, 160.55, -9.75], "lunga": [159.84, -9.37, 160.14, -9.52], "gilberts": [172.6, 3.4, 173.3, 0.9],
       "betio": [172.91, 1.37, 172.965, 1.335], "iwojima": [141.27, 24.82, 141.37, 24.74], "okinawa": [127.55, 26.9, 128.35, 26.05],
       "southokinawa": [127.6, 26.36, 127.9, 26.06], "philippines": [116.8, 19.6, 127.2, 4.8], "leyte": [124.1, 11.7, 125.35, 9.95],
       "luzon": [119.6, 18.8, 122.6, 13.4], "manilabay": [120.3, 14.9, 121.2, 14.2],
       "malaya": [99.5, 7.2, 104.6, 1.1], "singapore": [103.55, 1.5, 104.1, 1.2],
       "papua": [145.6, -5.9, 150.9, -10.9], "buna": [147.95, -8.55, 148.45, -8.85],
       "solomons": [154.5, -5.0, 159.5, -9.0], "newgeorgia": [156.9, -7.95, 157.75, -8.45], "bougainville": [154.6, -5.1, 156.0, -7.0],
       "attu": [172.75, 53.05, 173.95, 52.7], "marshalls": [161.5, 12.0, 172.5, 4.5], "aleutians": [172.4, 53.3, 178.2, 51.5], "kwajalein": [167.2, 9.5, 167.85, 8.65],
       "marianas": [144.4, 15.4, 146.0, 13.1], "saipan": [145.6, 15.32, 145.85, 14.9], "guam": [144.6, 13.7, 145.0, 13.2],
       "palau": [134.05, 7.8, 134.75, 6.85], "peleliu": [134.18, 7.08, 134.3, 6.96],
       "imphal": [93.0, 26.3, 95.6, 23.2],
       "shanghai": [118.4, 32.6, 122.2, 30.4], "xuzhou": [114.5, 36.0, 119.8, 32.4], "wuhan": [112.0, 32.0, 117.8, 28.5],
       "changsha": [111.6, 29.9, 114.2, 27.2], "ichigo": [105.5, 36.0, 117.0, 21.5],
       "mukden": [121.5, 43.2, 125.5, 40.5], "nomonhan": [117.4, 48.4, 119.4, 47.1], "manchuria45": [113.0, 54.0, 136.0, 37.5],
       "burma42": [92.0, 27.5, 101.5, 13.5], "arakan": [91.9, 21.6, 93.6, 19.6], "northburma": [95.5, 27.6, 99.3, 23.6],
       "meiktila": [94.3, 22.6, 97.0, 19.8], "changkufeng": [130.3, 42.62, 130.9, 42.28]}
INLAND = {"shanghai", "xuzhou", "wuhan", "changsha", "ichigo", "mukden", "nomonhan", "manchuria45", "burma42", "arakan", "northburma", "meiktila", "imphal"}
TOK = re.compile(r"[A-Za-z]|-?\d*\.?\d+")


def rings(d):
    out, cur, x, y, c, t, i = [], [], 0, 0, "M", TOK.findall(d), 0
    while i < len(t):
        if t[i].isalpha():
            c = t[i]; i += 1
            if c in "zZ":
                if cur: x, y = cur[0]; out.append(cur); cur = []
                continue
        rel = c.islower(); C = c.upper()
        if C in "ML":
            a, b = float(t[i]), float(t[i + 1]); i += 2
            x, y = (x + a, y + b) if rel else (a, b)
            if C == "M":
                if cur: out.append(cur)
                cur = []; c = "l" if rel else "L"
        elif C == "H": a = float(t[i]); i += 1; x = x + a if rel else a
        elif C == "V": a = float(t[i]); i += 1; y = y + a if rel else a
        else: raise SystemExit("curve " + c)
        cur.append((x, y))
    if cur: out.append(cur)
    return out


def dp(p, tol):
    if len(p) < 5: return p
    keep = {0, len(p) - 1, len(p) // 2}; st = [(0, len(p) // 2), (len(p) // 2, len(p) - 1)]
    while st:
        a, b = st.pop(); (ax, ay), (bx, by) = p[a], p[b]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); m, k = 0, None
        for i in range(a + 1, b):
            q = abs(dy * (p[i][0] - ax) - dx * (p[i][1] - ay)) / L if L else math.hypot(p[i][0] - ax, p[i][1] - ay)
            if q > m: m, k = q, i
        if m > tol: keep.add(k); st += [(a, k), (k, b)]
    return [p[i] for i in sorted(keep)]


unx = lambda x: 60.5 + x / 20
def uny(y): return math.degrees(2 * math.atan(math.exp(merc(55) - y / R)) - math.pi / 2)


S = ROOT / "research/froginawell"
main = ET.parse(S / "japan-empire-map.svg").getroot(); fine = ET.parse(S / "japan-empire-map-fine.svg").getroot()
fid = {g.get("data-for"): [p.get("d") for p in g.iter() if p.get("d")] for g in fine.iter() if g.get("data-for")}
whole = {e.get("data-for"): e.get("d") for e in main.iter() if e.get("class") == "whole"}
LAND = []
for k in ("solomons_gc", "solomons_us", "solomons_ml", "gilberts", "ryukyu", "ogasawara"): LAND += fid[k]
for k in ("nanyo", "guam", "newguinea_au", "malaya", "solomons_br", "solomons_al"): LAND += fid[k]
LAND += [whole["newguinea_au"]]
atom = lambda k: [p.get("d") for e in main.iter() if e.get("id") == "a-" + k for p in e.iter() if p.get("d")]
for k in ("papua_free", "aleutians", "aleutians_jp", "india", "burma", "siam", "siamgain", "malaya_thai", "contested_burma"): LAND += atom(k)
for k in ("china", "occupiedzone", "jehol", "manchuria", "manchukuo", "kwantung", "korea", "mongolia", "ussr", "indochina"): LAND += atom(k)
# Some atoms are "deferred" in the main map: their outlines live in the admin layer instead
adm = ET.parse(S / "japan-empire-map-admin.svg").getroot()
for g in adm.iter():
    if g.get("data-for") in ("burma", "siam", "siamgain", "indochina", "manchuria", "manchukuo", "korea", "jehol", "chahar", "suiyuan", "saharat", "taiwan", "japan", "sarawak", "brunei"):
        LAND += [p.get("d") for p in g.iter() if p.get("d")]
RIV = [d for e in main.iter() if e.get("id") in ("river-yangzi", "river-yellow_upper", "river-yellow_lower") for d in [e.get("d")] if d]
LAND += [whole["philippines"], whole["northborneo"]] + [p.get("d") for e in main.iter() if e.get("id") == "a-dei" for p in e.iter() if p.get("d")]
rs = [[(unx(x), uny(y)) for x, y in r] for d in LAND for r in rings(d)]
osm = [[(p["lon"], p["lat"]) for p in e["geometry"]] for e in json.load(open(ROOT / "research/osm/coast.json"))["elements"]]
osm = [g for g in osm if g[0] == g[-1]]
# Lunga coast and rivers on Guadalcanal, if fetched: join the open coast ways and close them inland
gc = ROOT / "research/osm/g3.json"; lunga, rivers = [], []
if gc.exists() and gc.read_text()[:1] == "{":
    el = json.load(open(gc))["elements"]
    W = [[(p["lon"], p["lat"]) for p in e["geometry"]] for e in el if e["tags"].get("natural")]
    rivers = [[(p["lon"], p["lat"]) for p in e["geometry"]] for e in el if e["tags"].get("waterway")]
    lunga = [w for w in W if w[0] == w[-1]]; W = [w for w in W if w[0] != w[-1]]
    while W:
        c = W.pop(0); go = True
        while go:
            go = False
            for w in W:
                if w[0] == c[-1]: c = c + w[1:]
                elif w[-1] == c[0]: c = w[:-1] + c
                else: continue
                W.remove(w); go = True; break
        print("lunga coast", len(c), c[0], c[-1]); lunga.append(c + [(c[-1][0], -10), (c[0][0], -10)])
out = {}
for key, (w, n, e, s) in BOX.items():
    H = 1000 * (merc(n) - merc(s)) / math.radians(e - w)
    src = osm if key in ("betio", "iwojima") else lunga if key == "lunga" and lunga else rs; d = ""; inside = []
    mx, my = (e - w) * .15, (n - s) * .15
    for r in src:
        xs = [p[0] for p in r]; ys = [p[1] for p in r]
        if max(xs) < w - mx or min(xs) > e + mx or max(ys) < s - my or min(ys) > n + my: continue
        q = [((x - w) / (e - w) * 1000, (merc(n) - merc(y)) / (merc(n) - merc(s)) * H) for x, y in r]
        if max(p[0] for p in q) - min(p[0] for p in q) < 2.5 and len(q) > 4 and key != "gilberts": continue
        q = dp(q, 2.2 if key in INLAND else .7)
        if len(q) > 2: d += "M" + "L".join(f"{x:.0f} {y:.0f}" if key == "philippines" or key in INLAND else f"{x:.1f} {y:.1f}" for x, y in q) + "z"
    out[key] = {"box": [w, n, e, s], "h": round(H), "d": d}
    if key in INLAND: out[key]["i"] = 1  # all land: drawn on a land background, outlines are borders
    if key in INLAND and RIV:
        rr = ""
        for d0 in RIV:
            for r in rings(d0):
                pts = [(unx(x), uny(y)) for x, y in r]
                if not any(w - mx < x < e + mx and s - my < y < n + my for x, y in pts): continue
                q = [((x - w) / (e - w) * 1000, (merc(n) - merc(y)) / (merc(n) - merc(s)) * H) for x, y in pts]
                rr += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in dp(q, .5))
        if rr: out[key]["r"] = rr
    if key == "lunga": out[key]["r"] = "".join("M" + "L".join(f"{(x - w) / (e - w) * 1000:.1f} {(merc(n) - merc(y)) / (merc(n) - merc(s)) * H:.1f}" for x, y in r) for r in rivers)
    print(key, round(H), len(d))
(ROOT / "site/battlemaps.js").write_text("/* Coastlines: froginawell.net Japanese Empire map; Betio and Iwo Jima © OpenStreetMap contributors (ODbL) */\nwindow.BMAP=" + json.dumps(out, separators=(",", ":")) + ";\n")
