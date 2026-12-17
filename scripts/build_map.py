"""Make site/mapdata.js: a light version of the froginawell.net Japanese Empire map.

Source: research/froginawell/japan-empire-map.svg (and -admin.svg).
Each territory's outline is simplified and tiny islets are dropped, except in
the Pacific groups, where every islet counts. Run: python3 -I scripts/build_map.py
"""
import json, math, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research/froginawell"
N = "{http://www.w3.org/2000/svg}"
TOK = re.compile(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?")


def rings(d):
    """Split absolute or relative M/L/H/V/Z path data into point lists."""
    out, cur, x, y, cmd, t, i = [], [], 0.0, 0.0, None, TOK.findall(d), 0
    while i < len(t):
        if t[i].isalpha():
            cmd = t[i]; i += 1
            if cmd in "zZ":
                if cur:
                    x, y = cur[0]; out.append(cur); cur = []
                continue
        rel = cmd.islower(); c = cmd.upper()
        if c in "ML":
            a, b = float(t[i]), float(t[i + 1]); i += 2
            x, y = (x + a, y + b) if rel else (a, b)
            if c == "M":
                if cur: out.append(cur)
                cur = []; cmd = "l" if rel else "L"
        elif c == "H":
            a = float(t[i]); i += 1; x = x + a if rel else a
        elif c == "V":
            a = float(t[i]); i += 1; y = y + a if rel else a
        else:
            raise SystemExit(f"curve command {cmd} not handled")
        cur.append((x, y))
    if cur: out.append(cur)
    return out


def area(p):
    return abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))) / 2


def dp(p, tol):
    if len(p) < 4: return p
    keep = [False] * len(p); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop(); (ax, ay), (bx, by) = p[a], p[b]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); m = 0; k = None
        for i in range(a + 1, b):
            px, py = p[i]
            q = abs(dy * (px - ax) - dx * (py - ay)) / L if L else math.hypot(px - ax, py - ay)
            if q > m: m, k = q, i
        if m > tol:
            keep[k] = True; st += [(a, k), (k, b)]
    return [q for q, f in zip(p, keep) if f]


def simp(ds, tol, least):
    out = []
    for d in ds:
        for r in rings(d):
            if area(r) < least or len(r) < 3: continue
            h = len(r) // 2
            q = dp(r[:h + 1], tol)[:-1] + dp(r[h:], tol)
            if len(q) < 3: q = r[:: max(1, len(r) // 4)]
            s, px, py = "", None, None
            for x, y in q:
                x, y = round(x * 10), round(y * 10)
                if px is None: s += f"M{x} {y}l"
                elif (x, y) != (px, py): s += f"{x - px} {y - py} "
                px, py = x, y
            out.append((s.strip() + "z").replace(" -", "-"))
    return "".join(out)


main = ET.parse(SRC / "japan-empire-map.svg").getroot()
admin = ET.parse(SRC / "japan-empire-map-admin.svg").getroot()
whole, atoms = {}, {}
for e in main.iter():
    if e.get("class") == "whole": whole.setdefault(e.get("data-for"), []).append(e.get("d"))
    i = e.get("id") or ""
    if i.startswith("a-"): atoms[i[2:]] = [x.get("d") for x in e.iter() if x.get("d")]
    if i == "clip-meng-held": atoms["mengjiang_held"] = [x.get("d") for x in e.iter() if x.get("d")]
    if i == "mengjiang-claim": atoms["mengjiang_claim"] = [e.get("d")]
    if i in ("extent-1942", "river-yangzi", "river-yellow_upper", "river-yellow_lower"):
        atoms[i] = [e.get("d")]
    if i == "a-china":
        prov = {k.get("data-prov"): k.get("d") for k in e if k.get("data-prov")}


# the "whole" outline for Malaya on the source map is only Singapore; the peninsula is in its state shapes
PREFER_ATOMS = {"malaya"}
def get(k): return (atoms.get(k) if k in PREFER_ATOMS else None) or whole.get(k) or atoms.get(k) or sys.exit("missing " + k)


# name: (parts, tolerance, smallest island kept), in map units of 1/20 degree
BIG, MID, ISLE = (0.7, 3), (0.35, 0.6), (0.08, 0.004)
P = {}
for k in "ussr mongolia tibet xinjiang india nepal bhutan australia".split(): P[k] = simp(get(k), *BIG)
# Tuva (independent until the Soviet annexation of October 1944) and the froginawell "other" atom: Afghanistan
# with a strip of eastern Iran at the western edge of the map
for k in ("tuva", "other"): P[k] = simp(get(k), *BIG)
for k in ("japan korea taiwan manchuria jehol chahar suiyuan mengjiang siam siamgain burma saharat indochina malaya "
          "malaya_thai sarawak northborneo brunei philippines newguinea_au ceylon timor_pt occupiedzone").split():
    P[k] = simp(get(k), *MID)
# small neighbours in South Asia that the "india" outline leaves out
for k in "sikkim goa pondicherry".split(): P[k] = simp(get(k), 0.2, 0.02)
# Mengjiang: the area really held (clip-meng-held) apart from the western part it only claimed (the Hetao and Ordos)
P["mengjiang"] = simp(atoms["mengjiang_held"], *MID)
# New Guinea: the source map masks the Moluccas province (which includes Dutch New Guinea) with clip-ng-unoccupied, the
# whole canvas minus the south and interior that Japan never held. Keep that hole so the site can mask the same way.
for e in main.iter():
    if e.get("id") == "clip-ng-unoccupied":
        d = next(x.get("d") for x in e.iter() if x.get("d"))
        P["ngfree"] = "".join("M" + "L".join(f"{round(x*10)} {round(y*10)}" for x, y in r) + "Z"
                              for r in rings(d) if not (min(x for x, _ in r) <= 0 and max(x for x, _ in r) >= 2900))
P["mengjiang_claim"] = simp(atoms["mengjiang_claim"], *MID)
P["dei"] = simp(get("dei"), 0.5, 2)
for k in ("karafuto chishima ryukyu ogasawara nanyo kwantung hongkong weihaiwei guangzhouwan andaman solomons_br solomons_gc "
          "solomons_us solomons_ml solomons_al gilberts nauru_au guam wake aleutians aleutians_jp hawaii ellice").split():
    P[k] = simp(get(k), *ISLE)
for k in ("mandate_jp", "extent-1942"): P[k] = simp(get(k), 0.6, 0)
china = {k: simp([v], 0.5, 1.5) for k, v in prov.items()}


def line(ds):
    s = ""
    for d in ds:
        for r in rings(d):
            s += "M" + "L".join(f"{round(x*10)} {round(y*10)}" for x, y in dp(r, 0.5))
    return s


P["rivers"] = line(atoms["river-yangzi"] + atoms["river-yellow_upper"])
# The Yellow River below the Huayuankou breach has two courses, both from the froginawell student map (its
# 1930 and 1942 sheets). Before June 1938, the 1855 bed to the Gulf of Chihli; the tail out through the delta
# is its YELLOW_TAIL (Natural Earth's centreline stops short of the sea). From the breach of 9 June 1938, the
# flood course down the Jialu, Ying and Huai to Hongze Lake, the Grand Canal and the Yangtze: its YELLOW_1938,
# traced from the channel map at disasterhistory.org (Courtney, after Saito et al. 2000).
def ll(pts):
    k = math.log(math.tan(math.pi / 4 + 55 * math.pi / 360))
    return "M" + "L".join(f"{(lo - 60.5) * 20:.2f} {(k - math.log(math.tan(math.pi / 4 + math.radians(la) / 2))) * 11459.1559 / 10:.2f}" for lo, la in pts)
YELLOW_TAIL = [(118.77, 37.77), (119.035, 37.803), (119.100, 37.788), (119.160, 37.775), (119.225, 37.760)]
YELLOW_1938 = [(113.68, 34.92), (114.02, 34.72), (114.19, 34.41), (114.39, 34.06), (114.53, 33.79), (114.65, 33.63),
    (115.10, 33.40), (115.36, 33.26), (115.82, 32.90), (116.26, 32.63), (116.53, 32.53), (116.79, 32.55), (117.36, 32.94),
    (117.89, 33.14), (118.22, 33.46), (118.55, 33.30), (119.02, 33.02), (119.44, 32.79), (119.42, 32.55), (119.50, 32.24)]
P["yr_old"] = line(atoms["river-yellow_lower"] + [ll(YELLOW_TAIL)])
P["yr_new"] = line([ll(YELLOW_1938)])
# Provinces of the Philippines: research/froginawell/ph-provinces.geojson, cut from the froginawell student
# map's administrative layer (deploy/gis/sub-units.geojson)
php = {}
for f in json.load(open(ROOT / "research/froginawell/ph-provinces.geojson"))["features"]:
    n = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", f["properties"]["name"])
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    php[n] = simp([ll(r) + "Z" for poly in polys for r in poly[:1]], *MID)
# Some territories were only partly lost by the surrender: split off the islands that were lost, by their position
def lonlat(x, y): return 60.5 + x / 20, math.degrees(2 * math.atan(math.exp(math.log(math.tan(math.pi / 4 + 55 * math.pi / 360)) - y * 10 / 11459.1559)) - math.pi / 2)
def split(ds, test):
    yes, no = [], []
    for d in ds:
        for r in rings(d):
            cx, cy = sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
            (yes if test(*lonlat(cx, cy)) else no).append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in r) + "Z")
    return yes, no
SPLITS = {  # new key: (from key, test on lon, lat)
    "ryukyu_oki": ("ryukyu", lambda lo, la: 127.2 <= lo <= 128.5 and 25.9 <= la <= 27.0),
    "iwojima": ("ogasawara", lambda lo, la: 24.0 <= la <= 25.6 and lo <= 141.7),
    "nanyo_mars": ("nanyo", lambda lo, la: (166.6 <= lo <= 167.9 and 8.6 <= la <= 9.5) or (170.9 <= lo <= 171.5 and 6.9 <= la <= 7.3) or (162.0 <= lo <= 162.5 and 11.2 <= la <= 11.8)),
    "nanyo_sai": ("nanyo", lambda lo, la: 145.4 <= lo <= 146.0 and 14.8 <= la <= 15.4),
    "nanyo_pel": ("nanyo", lambda lo, la: 134.05 <= lo <= 134.3 and 6.8 <= la <= 7.1),
    "dei_ng": ("dei", lambda lo, la: (lo >= 130.9 and la < 0) or (128.1 <= lo <= 128.8 and 1.9 <= la <= 2.8)),
    "nbritain": ("newguinea_au", lambda lo, la: 148.2 <= lo <= 153.8 and -6.7 <= la <= -2.2),
}
SRC = {}
for k, (f, test) in SPLITS.items():
    base = SRC.get(f) or [d for d in ([get(f)] if isinstance(get(f), str) else get(f))]
    yes, no = split(base, test)
    SRC[f] = no; SRC[k] = yes
    print("split", k, "from", f, len(yes), "rings, left", len(no))
for k, v in SRC.items():
    P[k] = simp(v, *(ISLE if k in ("ryukyu", "ryukyu_oki", "iwojima", "ogasawara", "nanyo", "nanyo_mars", "nanyo_sai", "nanyo_pel") else MID if k not in ("dei", "dei_ng") else (0.5, 2)))
# Province borders inside Manchuria, from the admin layer: the three Chinese provinces, then the Manchukuo provinces
mprov = {}
for g in admin.iter():
    if g.get("data-for") in ("manchuria", "manchukuo"):
        mprov["old" if g.get("data-for") == "manchuria" else "mk"] = {c.get("data-prov"): simp([c.get("d")], *MID) for c in g if c.get("d")}
# the outer border of Manchuria: edges used by only one of the three provinces (inner borders are shared)
def outer(ds):
    segs, rs = {}, []
    for d in ds:
        for r in rings(d):
            q = [(round(x, 3), round(y, 3)) for x, y in r]; rs.append(q)
            for a, b in zip(q, q[1:] + q[:1]): segs[frozenset((a, b))] = segs.get(frozenset((a, b)), 0) + 1
    out, cur = "", []
    for q in rs:
        for a, b in zip(q, q[1:] + q[:1]):
            if segs[frozenset((a, b))] == 1:
                if not cur: cur = [a]
                cur.append(b)
            elif cur: out += "M" + "L".join(f"{round(x*10)} {round(y*10)}" for x, y in dp(cur, 0.5)); cur = []
        if cur: out += "M" + "L".join(f"{round(x*10)} {round(y*10)}" for x, y in dp(cur, 0.5)); cur = []
    return out
mprov["edge"] = outer([c.get("d") for g in admin.iter() if g.get("data-for") == "manchuria" for c in g if c.get("d")])
# Communist base areas and guerrilla zones as of 1941-42 (Wu Yuexing's atlas, p. 199, as traced on the source map)
ccp = {}
for e in main.iter():
    if e.get("id") == "a-ccp":
        ccp = {c.get("data-prov"): simp([c.get("d")], *MID) for c in e if c.get("data-prov")}
print("ccp bases", len(ccp))

# The 1944-45 Ichi-go corridor: belts about 30 km either side of the railways and river lines Japan took, one per
# stretch, so each can switch on as its last town fell and off when it was given up (dates in data/territory.js;
# towns and dates from the books, see the territory notes). Built from lon/lat; not on the source map.
def fwd(lo, la): return (lo - 60.5) * 20, (math.log(math.tan(math.pi / 4 + 55 * math.pi / 360)) - math.log(math.tan(math.pi / 4 + la * math.pi / 360))) * 11459.1559 / 10
def ribbon(pts, w=6.0):
    q = [fwd(*p) for p in pts]
    if len(q) == 1:
        x, y = q[0]; return "M" + "L".join(f"{round((x + w * math.cos(a)) * 10)} {round((y + w * math.sin(a)) * 10)}" for a in [i * math.pi / 8 for i in range(16)]) + "z"
    def nrm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; return -dy / L, dx / L
    left, right = [], []
    for i, p in enumerate(q):
        ns = [nrm(q[i - 1], p)] if i else []
        if i < len(q) - 1: ns.append(nrm(p, q[i + 1]))
        nx, ny = sum(n[0] for n in ns), sum(n[1] for n in ns); L = math.hypot(nx, ny) or 1; nx, ny = nx / L, ny / L
        c = max(0.5, (nx * ns[0][0] + ny * ns[0][1]))  # miter, limited
        left.append((p[0] + nx * w / c, p[1] + ny * w / c)); right.append((p[0] - nx * w / c, p[1] - ny * w / c))
    def cap(p, a0):
        return [(p[0] + w * math.cos(a0 + k * math.pi / 6), p[1] + w * math.sin(a0 + k * math.pi / 6)) for k in range(1, 6)]
    e, s0 = q[-1], q[0]
    n1 = nrm(q[-2], e); a1 = math.atan2(n1[1], n1[0]); n0 = nrm(s0, q[1]); a0 = math.atan2(-n0[1], -n0[0])
    ring = left + cap(e, a1 + 0) [::-1][::-1] + right[::-1] + cap(s0, a0)
    # the caps run from the left side round the end to the right side
    ring = left + [(e[0] + w * math.cos(a1 - k * math.pi / 6), e[1] + w * math.sin(a1 - k * math.pi / 6)) for k in range(1, 6)] + right[::-1] + [(s0[0] + w * math.cos(a0 - k * math.pi / 6), s0[1] + w * math.sin(a0 - k * math.pi / 6)) for k in range(1, 6)]
    return "M" + "L".join(f"{round(x * 10)} {round(y * 10)}" for x, y in ring) + "z"
CORRIDOR = {
    "ig_henan": [(113.65, 34.75), (113.85, 34.03), (114.0, 33.58), (114.02, 32.98), (114.07, 32.13)],
    "ig_luoyang": [(113.65, 34.75), (112.98, 34.77), (112.45, 34.62)],
    "ig_changsha": [(113.13, 29.37), (113.08, 28.8), (112.98, 28.2)],
    "ig_hengyang": [(112.98, 28.2), (113.13, 27.83), (112.87, 27.23), (112.6, 26.9)],
    "ig_guilin": [(112.6, 26.9), (111.85, 26.58), (111.6, 26.22), (111.07, 25.93), (110.67, 25.6), (110.29, 25.27)],
    "ig_liuzhou": [(110.29, 25.27), (109.98, 24.98), (109.75, 24.48), (109.41, 24.33)],
    "ig_nanning": [(109.41, 24.33), (109.23, 23.75), (108.8, 23.22), (108.32, 22.82)],
    "ig_xijiang": [(113.26, 23.13), (112.9, 23.16), (112.47, 23.05), (111.78, 23.15), (111.28, 23.48), (110.4, 23.54), (110.08, 23.4), (109.6, 23.1)],
    "ig_yuehan": [(112.6, 26.9), (112.85, 26.42), (113.03, 25.8), (113.35, 25.13), (113.6, 24.8), (113.4, 24.18), (113.26, 23.13)],
    "ig_ganzhou": [(114.5, 26.33), (114.93, 25.83), (114.3, 25.12), (113.6, 24.8)],
    "ig_wenzhou": [(120.7, 28.0)],
    "ig_fuzhou": [(119.3, 26.08)],
}
for k, pts in CORRIDOR.items(): P[k] = ribbon(pts)
out = {"lon0": 60.5, "latMax": 55.0, "ppd": 200, "r": 11459.1559, "w": 29100, "h": 15849, "p": P, "china": china, "mprov": mprov, "ccp": ccp, "php": php}
f = ROOT / "site/mapdata.js"
f.write_text("/* Outlines simplified from the Japanese Empire map at froginawell.net/reference/japanese-empire/ */\nwindow.IJAMAP="
             + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n")
print(f.stat().st_size, {k: len(v) for k, v in P.items()}, {k: len(v) for k, v in china.items()})
