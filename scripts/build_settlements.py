"""Build data/settlements.js for the map's "All settlements" layer.

Two lists, merged:
1. The sized city list of the froginawell student map (data/cities.csv in
   japanese-empire-student-map): 545 places with populations c.1920-1950 and a
   size tier (largest, large, medium, small) chosen from them.
2. The towns in this project's own gazetteer (data/gazetteer.js) that are not
   within about 12 km of one of those. They have no population here, so they
   get the smallest mark. Regions, rivers, islands, passes and mountains in the
   gazetteer are left out by name (NOT_TOWN below).
Output rows: [name, lon, lat, tier], tier 0 largest .. 3 small, 4 gazetteer only.
"""
import csv, json, subprocess, unicodedata, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV = pathlib.Path("/Users/kml/shell/japanese-empire/japanese-empire-student-map/data/cities.csv")
TIER = {"largest": 0, "large": 1, "medium": 2, "small": 3}
TONE = re.compile("[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]")
NOT_TOWN = set("""northern Chiba|eastern Chiba|Sano and Tochigi|Kyushu|Shikoku|Hokkaido|Jeju|Taiwan|Southern Taiwan|South of Kaohsiung|Miyako-jima|Eastern Manchuria|Western Manchuria|Northern Manchuria|Nomonhan|Khalkhin Gol|Hebei|Yongding River|southern Hebei|Chahar|Shanxi|Niangziguan|southern Shanxi|South-eastern Shanxi|eastern Shanxi|Pingxingguan|northern Shanxi|Taihang|Shandong|northern Jiangsu|Henan|northern Henan|North China|Tianjin–Pukou railway|Lake Tai|Hangzhou Bay|Lower Yangtze|Yangtze north bank|Yangtze valley|Anhui|southern Anhui|Dabie Mountains|Hubei|Dahongshan|southern Hubei|Lushan|Wanjialing|Northern Jiangxi|Hunan|Southern Hunan|Western Hunan|Pearl River delta|Daya Bay|West River|Hainan|Guangxi|Fujian|Tonkin|Northern Indochina|Northern French Indochina|Southern Indochina|Thailand|northern Thailand|Thai border|Malaya|Northern Malaya|Java|Eastern Java|Timor|Sumba|Sumbawa|Lesser Sundas|Ceram|Halmahera|Morotai|Hukawng|Sittang|Chindwin|Irrawaddy|Shan States|Arakan|Southern Burma|Upper Burma|South of Mandalay|Pegu Yoma|Western Yunnan|Burma|Lower Burma|Songshan|Ramree|Luzon|Northern Luzon|Southern Luzon|Cagayan|Balete|Bataan|Corregidor|central Luzon|Lamon Bay|Hills east of Manila|Bicol|Leyte|Western Leyte|Mt Pina|Panay|Visayan Islands|Visayas|Mindanao|Cotabato|Davao hills|Agusan valley|Philippines|western New Britain|Cape Gloucester|Guadalcanal|Bougainville|New Georgia|Hansa Bay|Sattelberg|Saruwaged|north coast|Driniumor|Prince Alexander|Biak|Noemfoor|Kumusi|Tinian|Truk|Peleliu|Hahajima|Iwo Jima|Kwajalein|Eniwetok|Makin|Midway convoy|Attu|Kiska|Shumshu|Simushir|Kuril|Amami Oshima|Mufushan|Kalijati|Kokoda|Gona|Buna|Oivi|Ioribaiwa|Isurava|Giruwa|Saipan|Guam|Okinawa|Manchuria|Korea|Mongolia|Inner Mongolia|Indochina|Sumatra|Borneo|Celebes|New Guinea|New Britain|Solomons|Marshall Islands|Gilbert Islands|Marianas|Palau|Aleutians|Sakhalin|Karafuto""".split("|"))

def name(n):
    m = re.match(r"^(.*?) \((.*)\)$", n)
    if m and TONE.search(m.group(1)):          # Chinese: pinyin without tone marks
        return "".join(c for c in unicodedata.normalize("NFD", m.group(1)) if unicodedata.category(c) != "Mn")
    return n

rows = []
for r in csv.DictReader(open(CSV, encoding="utf-8")):
    if r["size_tier"] in TIER and r["lat"] and r["lon"]:
        rows.append([name(r["name_en"]), float(r["lon"]), float(r["lat"]), TIER[r["size_tier"]]])
G = json.loads(subprocess.check_output(["node", "-e", "process.stdout.write(JSON.stringify(require('./data/gazetteer.js').G))"], cwd=ROOT))
gaz = 0
for n, (lo, la) in G.items():
    if n in NOT_TOWN or any(abs(r[1] - lo) < .12 and abs(r[2] - la) < .12 for r in rows): continue
    rows.append([n, lo, la, 4]); gaz += 1
rows.sort(key=lambda r: r[3])
out = ROOT / "data/settlements.js"
out.write_text("// All settlements layer. Built by scripts/build_settlements.py: sized cities from the froginawell student map's\n"
               "// city list (populations c.1920-1950), then towns from data/gazetteer.js (tier 4, no population). [name,lon,lat,tier]\n"
               "module.exports=" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(len(rows), "settlements,", gaz, "from the gazetteer only")
