"""Merge the Allied research files (research/allied/*.json, one per agent) into data/allied/allied.json,
in the data/forces format with kind 'ally'. Duplicate ids are folded together by ALIAS; Chinese formations
are left out because they have their own layer (data/china)."""
import json, glob, math, re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALIAS = {
 'us-xxivcorps':'us-24corps','us-2raiderbn':'us-2raider','in-xvcorps':'uk-xvcorps','in-25dragoons':'uk-25dragoons',
 'uk-81wafdiv':'uk-81wadiv','wa-81div':'uk-81wadiv','in-4corps':'uk-ivcorps','in-ivcorps':'uk-ivcorps',
 'us-7thmar':'us-7mar','us-7marines':'us-7mar','us-8marines':'us-8mar','us-8thmar':'us-8mar','us-1raiderbn':'us-1raider',
 'us-1parabn':'us-1para-bn','us-americaldiv':'us-americal','us-xivcorps':'us-14corps','us-vac':'us-5amphcorps',
 'us-106thinf':'us-106inf','us-6thArmy-alamo':'us-6army','us-1raidreg':'us-1raiderreg','us-1raiderregt':'us-1raiderreg',
 'us-1marraiderregt':'us-1raiderreg','us-4raiderbn':'us-4raider','us-4raidbn':'us-4raider','uk-burdiv':'uk-1burdiv',
 'uk-chindits-77bde':'uk-chindit77','us-3raiderbn':'us-3raider','us-2raiderregt-prov':'us-2raiderreg','us-xcorps':'us-10corps',
 'us-22marines':'us-22mar','us-22ndmarines':'us-22mar','us-4marines':'us-4mar','us-4thmar':'us-4mar','us-4thmarines':'us-4mar',
 'us-1marpara':'us-1para','us-11airborne':'us-11airdiv','us-iiiamphcorps':'us-3amphcorps','us-2marbde-reinf':'us-2marbde',
 'us-defforce-samoa':'us-defforcesamoa','us-feaf':'us-faf','us-harbordef-manila':'us-harbordef','us-philippine-div':'us-phildiv',
 'us-tg1-vac':'us-tg1vac','us-visayan-force':'us-visminforce','us-5307':'us-merrill',
 'us-ph-1corps':'us-1phcorps','us-usaffe-icorps':'us-1phcorps','us-1corps-bataan':'us-1phcorps','us-wainwright-corps':'us-1phcorps',
 'us-ph-2corps':'us-2phcorps','us-usaffe-iicorps':'us-2phcorps','ph-ii-corps-bataan':'us-2phcorps','ph-bataan':'us-luzonforce',
 'us-tf38':'us-tf58','us-taskforce-a':'us-tfa','au-bougainville-1944':'au-2corps','nz-fijicommando':'nz-fiji-guerrillas',
 'fj-commandos':'nz-fiji-guerrillas','us-37infdiv-nz':'us-37infdiv','us-2mardiv-adv':'us-2mardiv','uk-25dragoons':'uk-25dragoons','uk-26div':'in-26div','uk-255armdbde':'in-255armdbde','us-5marines':'us-5mar','au-wewak-1944':'au-6div'}
DROP = {'us-3mar-xx','us-bataan-corps'}
NAME = {'us-tf58':'Fast Carrier Task Force (TF 58 / TF 38)','us-1phcorps':'Philippine I Corps (Wainwright), Bataan','us-2phcorps':'Philippine II Corps (Parker), Bataan',
 'uk-xvcorps':'XV Indian Corps','uk-ivcorps':'IV Corps','uk-81wadiv':'81st West African Division','us-merrill':"5307th Composite Unit (Merrill's Marauders)",
 'us-4mar':'4th Marines','us-7mar':'7th Marines','us-8mar':'8th Marines','us-22mar':'22nd Marines','us-1raiderreg':'1st Marine Raider Regiment',
 'us-6army':'Sixth Army (Alamo Force)','us-luzonforce':'Luzon Force (Bataan)','au-2corps':'II Australian Corps','nz-fiji-guerrillas':'Fiji Guerrillas (commandos)',
 'us-2mardiv':'2nd Marine Division','us-tfa':'Task Force A (Third Fleet Landing Force)','us-5amphcorps':'V Amphibious Corps','us-24corps':'XXIV Corps','us-14corps':'XIV Corps',
 'us-10corps':'X Corps','us-3amphcorps':'III Amphibious Corps','us-1amphcorps':'I Marine Amphibious Corps','us-11airdiv':'11th Airborne Division'}
NAT = {'US':'American','UK':'British','IN':'Indian','AU':'Australian','NZ':'New Zealand','NL':'Dutch','PH':'Filipino','WA':'West African','EA':'East African','FJ':'Fijian','SU':'Soviet','MN':'Mongolian'}
QR = {'sure':0,'approx':1,'disputed':2}
def fix_src(L):
    # a row that cites one of our own battle files cites that page's main articles instead
    o = []
    for x in L:
        m = re.match(r'data/battles/(\w+)\.json', x)
        if m:
            b = json.load(open(os.path.join(R, 'data/battles', m.group(1) + '.json')))
            main = [y for y in b.get('sources', []) if y.startswith('en:Battle')][:1] + [y for y in b.get('sources', []) if y.startswith('ja:')][:1]
            o += [y for y in main if y not in o]
        elif x not in o: o.append(x)
    return o
CLEAN = [(r'Per en wiki and data/battles/okinawa\.json', 'The English article on the battle says'), (r'\ben wiki\b', 'the English article'), (r'\bja wiki\b', 'the Japanese article'),
 (r'\bthe cached (sources|pages|text)\b', 'the sources used'), (r'\bother cached pages\b', 'other sources used'), (r'\bin (the )?cache\b', 'in the sources used'),
 (r'\ba cached page\b', 'a source'), (r' \(per the page\)', ''), (r'^Why: ', ''), (r'\b[Tt]he old row\b', 'The earlier reading'), (r"\b[Tt]he row's\b", "this entry's"), (r'\b[Tt]he row\b', lambda m: 'This entry' if m.group(0)[0] == 'T' else 'this entry'),
 (r'\bthis row\b', 'this entry'), (r'\bthe old reading\b', 'the earlier reading'), (r'\bnot in the data\b', 'not shown on the map'), (r'\bcached\b', ''), (r' \(partly illegible OCR\)', ''), (r'  +', ' ')]
def clean(t):
    for a, b in CLEAN: t = re.sub(a, b, t)
    return t
def ymd(s, end=False):
    s = str(s).strip()
    if re.fullmatch(r'\d{4}', s): return s + ('-12-31' if end else '-01-01')
    if re.fullmatch(r'\d{4}-\d{2}', s): return s + ('-28' if end else '-01')
    return s[:10]
def dist(a, b): return math.hypot((a[0]-b[0])*math.cos(math.radians((a[1]+b[1])/2)), a[1]-b[1]) * 111
ORD = {'First':1,'Second':2,'Third':3,'Fifth':5,'Sixth':6,'Seventh':7,'Eighth':8,'Tenth':10,'Thirteenth':13,'Fourteenth':14,'Twentieth':20}
SH = {'abda-command':'ABDA','au-2corps':'II Aus','au-1corps':'I Aus','au-ambon-bn':'Gull','au-java-troops':'Aus Java','au-rabaul-garrison':'Lark','au-timor-commandos':'2/2 Ind',
 'au-timor-force':'Sparrow','au-wewak-1944':'6 Aus','au-milnebay':'Milne','in-kuching-bn':'2/15 Pjb','nl-ambon-timor':'KNIL','nl-knil-java':'KNIL','nl-knil-sumatra':'KNIL',
 'nz-fiji-guerrillas':'Fiji','ph-army-divs':'PA','ph-northluzonforce':'NLF','ph-southluzonforce':'SLF','ph-visayas-mindanao':'V-M','uk-burcorps':'Burcorps','uk-chindits':'Chindit',
 'uk-hkgarrison':'HK','uk-rn-landing-yokosuka':'RN','us-24corpsarty':'XXIV Art','us-1phcorps':'I PA','us-2phcorps':'II PA','us-1amphcorps':'IMAC','us-3amphcorps':'IIIAC',
 'us-5amphcorps':'VAC','us-tg1vac':'TG1','us-adcgroup-1mardiv':'ADC 1MD','us-alaskadef':'Alaska DC','us-1raiderbn-1parabn':'1 Rdr+P','us-xxbc':'XX BC','us-1para-bn':'1 Pr Bn','us-6rangers':'6 Rngr',
 'us-2esb':'2 ESB','us-3esb':'3 ESB','uk-1malayabde':'1 Mal','uk-2malayabde':'2 Mal','uk-chindits-3wabde':'3 WA','au-1corps':'I Aus','us-americal':'Amer','us-112cav':'112 Cav',
 'us-merrill':'Galahad','us-luzonforce':'Luzon F','us-visminforce':'V-M F','us-usaffe':'USAFFE','us-usfip':'USFIP','us-cbi':'CBI','us-usfct':'USFCT','us-ncac':'NCAC',
 'us-harbordef':'HD Manila','us-avg':'AVG','us-faf':'FEAF','us-comsopac':'SoPac','us-sopacmarprovcorps':'SPMPC','us-phibcorpspacfleet':'PhibCorps','us-amphtrngforce9':'ATF9',
 'us-cam-div':'CAM','us-phildiv':'Phil D','us-guam-1941':'Guam','us-mbguam':'MB Guam','us-navrifbn':'NRB','us-vmf211':'VMF-211','us-leatherback':'Leather','us-mindorotf':'Mindoro',
 'us-tfbrewer':'Brewer','us-tfa':'TF A','us-tg-a-imac':'TG A','us-defforcesamoa':'Samoa','us-defforce-funafuti':'Funafuti','us-defforce-wallis':'Wallis','us-magszam':'MAG Zam',
 'us-vac-arty':'VAC Art','us-pacfleet':'PacFlt','us-asiaticfleet':'AsFlt','us-68aaabde':'68 AA','us-198ca':'198 CA','us-1marbde-prov':'1 MB Ice','us-1provmarbde':'1 PMB',
 'us-2marbde':'2 MB','us-3marbde':'3 MB','us-5mar':'5 USMC','uk-49div':'49 Br','in-50parabde':'50 Para','in-255armdbde':'255 Arm','uk-7armdbde':'7 Arm','uk-2westyorks':'2 WYork',
 'uk-25dragoons':'25 Drg','uk-14army':'14A','au-26bde':'26 Aus','au-39bn':'39 Aus','us-10corps':'X','us-11corps':'XI','us-14corps':'XIV','us-24corps':'XXIV','us-1corps':'I'}
def short(i, name, level, nat):
    if i in SH: return SH[i]
    n = re.search(r'(\d+)', name); n = n.group(1) if n else ''
    if not n:
        w = re.search(r'\b(' + '|'.join(ORD) + r')\b', name); n = str(ORD[w.group(1)]) if w else ''
    rom = re.match(r'([IVXL]+) ', name)
    if i.startswith('us-tf') and n: return 'TF' + n
    if level == 'fleet' and n: return n + ' Flt'
    if level == 'airforce' and n: return n + ' AF'
    if 'Marine Division' in name and n: return n + ' MarD'
    if re.search(r'Airborne', name) and n: return n + ' Abn'
    if re.search(r'Cavalry Division', name) and n: return n + ' Cav'
    if 'Americal' in name: return 'Amer'
    if level == 'corps' and rom: return rom.group(1)
    if level == 'corps' and 'Amphibious' in name and n: return n + ' AC'
    if level == 'army' and re.search(r'(Sixth|Eighth|Tenth|Fourteenth)', name): return {'Sixth':'6A','Eighth':'8A','Tenth':'10A','Fourteenth':'14A'}[re.search(r'(Sixth|Eighth|Tenth|Fourteenth)', name).group(1)]
    if level == 'division' and n:
        tag = {'US':'','IN':' Ind','UK':' Br','AU':' Aus','NZ':' NZ','WA':' WA','EA':' EA'}.get(nat, '')
        if nat == 'UK' and 'West African' in name: tag = ' WA'
        return n + tag
    if re.search(r'Marines\b', name) and n: return n + ' USMC'
    if 'Raider' in name and n: return n + (' RdR' if level == 'regiment' else ' Rdr')
    if 'Defense Battalion' in name and n: return n + ' Def'
    if 'Parachute' in name and n: return n + ' Para'
    if level == 'regiment' and n: return n + ' Inf' if 'Infantry' in name or 'RCT' in name or 'Combat Team' in name else n + ' Rgt'
    if level == 'brigade' and n: return n + ' Bde'
    if n: return n
    return ''.join(w[0] for w in re.findall(r'[A-Z][a-z]+', name))[:4] or name[:4]
G = {}
for f in sorted(glob.glob(os.path.join(R, 'research/allied/*.json'))):
    for u in json.load(open(f)).get('units', []):
        if u.get('nation') == 'CN' or u['id'] in DROP or not u['rows']: continue
        cid = ALIAS.get(u['id'], u['id'])
        g = G.setdefault(cid, {'names': [], 'nation': u['nation'], 'level': u['level'], 'branch': u['branch'], 'rows': [], 'src': [], 'note': []})
        if u.get('sh'): SH.setdefault(cid, u['sh'])
        g['names'].append(u['name']); g['src'] += fix_src(u.get('src', []))
        if u.get('note'): g['note'].append(clean(u['note']))
        if u['id'] == cid: g['level'] = u['level']; g['nation'] = u['nation']
        for r in u['rows']: g['rows'].append(dict(r, _f=os.path.basename(f)))
out = []; dropped = 0
for cid, g in sorted(G.items()):
    rows = []
    for r in g['rows']:
        lo, la = r['ll']
        if lo < 0: lo += 360
        if 150 < lo < 180 and re.search(r'Hawai|Oahu|Maui|Pearl Harbor|Midway|Samoa|Wallis|Kahului|Camp Tarawa|Hilo|Adak|Tutuila|Upolu|Bora Bora|Tonga', r['place']) and not re.search(r'Kiska|Attu', r['place']): lo = 360 - lo
        if not (60 <= lo <= 240 and -48 <= la <= 58): dropped += 1; continue   # off the map (America, Europe, the Middle East)
        rows.append({'f': ymd(r['from']), 't': ymd(r['to'], True) if r.get('to') else '', 'pl': r['place'], 'll': [round(lo, 3), round(la, 3)], 'q': r.get('q', 'approx'),
                     'r': r.get('r') or 0, 'n': [clean(r['note'])] if r.get('note') else [], 'src': fix_src(r.get('src', [])), 'fx': r['_f'].startswith(('morton-', 'fix-'))})
    rows.sort(key=lambda x: (x['f'], QR.get(x['q'], 1), x['r']))
    import datetime
    for i, r in enumerate(rows):
        if not re.match(r'\d{4}-\d{2}-\d{2}', r['t'] or ''):
            nxt = [x['f'] for x in rows[i+1:] if x['f'] > r['f'] and dist(x['ll'], r['ll']) > 150]
            r['t'] = (datetime.date.fromisoformat(nxt[0]) - datetime.timedelta(days=1)).isoformat() if nxt else (datetime.date.fromisoformat(r['f']) + datetime.timedelta(days=60)).isoformat()
    kept = []
    for r in rows:
        m = None
        for k in kept:
            ov = min(k['t'], r['t']) >= max(k['f'], r['f'])
            if ov and dist(k['ll'], r['ll']) < 150 and not ((r['fx'] or k['fx']) and r['f'] > k['f']): m = k; break   # a later row from a fact-check file is a successor, kept apart: its correction cuts the row it would merge into
        if m:
            if QR.get(r['q'], 1) < QR.get(m['q'], 1) or (r['q'] == m['q'] and r['r'] and (not m['r'] or r['r'] < m['r'])):
                m.update(pl=r['pl'], ll=r['ll'], q=r['q'], r=r['r'])
            m['f'] = min(m['f'], r['f']); m['t'] = max(m['t'], r['t'])
            m['n'] += [x for x in r['n'] if x not in m['n']]; m['src'] += [s for s in r['src'] if s not in m['src']]
        else: kept.append(r)
    if not kept: continue
    kept.sort(key=lambda x: x['f'])
    name = NAME.get(cid) or min(g['names'], key=lambda s: (len(re.sub(r'\(.*?\)', '', s)), s))
    src = []
    for r in kept:
        for s in r['src']:
            if s not in src: src.append(s)
    for s in g['src']:
        if s not in src: src.append(s)
    nat = g['nation']
    out.append({'id': 'al-' + cid, 'name': name, 'sh': short(cid, name, g['level'], nat), 'kind': 'ally', 'nation': nat, 'natl': NAT.get(nat, nat), 'level': g['level'],
        'rows': [[r['f'], r['pl'], r['ll'][0], r['ll'][1], (' '.join(r['n']) + ('' if r['q'] != 'disputed' else ' Sources disagree on this.')).strip() + (' [[' + '; '.join(r['src']) + ']]' if r['src'] else ''), r['q'] != 'sure', r['t']] for r in kept],
        'end': max(r['t'] for r in kept), 'fate': 'ally', 'note': ' '.join(dict.fromkeys(g['note'])), 'src': src})
# fact-check files (research/allied/morton-*.json): confirm, correct, drop or flag rows of the merged data
BYID = {x['id']: x for x in out}; applied = {'confirm': 0, 'correct': 0, 'drop': 0, 'flag': 0}; missed = []
def cite(L): return ' [[' + '; '.join(L) + ']]' if L else ''
def find(e):
    u = BYID.get(e['id'] if e['id'].startswith('al-') else 'al-' + ALIAS.get(e['id'], e['id']))
    if not u: return None, None
    f = ymd(e.get('from', '')); rp = (e.get('row_place') or '').lower()
    if rp:
        for r in u['rows']:
            if r[0] == f and (rp in r[1].lower() or r[1].lower() in rp): return u, r
    for r in u['rows']:
        if r[0] == f: return u, r
    for r in u['rows']:
        if r[0] <= f <= r[6]: return u, r
    return u, None
for f in sorted(glob.glob(os.path.join(R, 'research/allied/morton-*.json')) + glob.glob(os.path.join(R, 'research/allied/fix-*.json'))):
    d = json.load(open(f))
    for kind in ('confirm', 'correct', 'flag', 'drop'):
        for e in d.get(kind, []):
            u, r = find(e)
            if not r: missed.append(kind + ' ' + e.get('id', '?') + ' ' + str(e.get('from'))); continue
            src = [x for x in e.get('src', []) if x not in u['src']]; u['src'] += src
            note = clean(e.get('note', '')).strip()
            if kind == 'confirm':
                r[4] = r[4].rstrip() + (' ' + note if note else '') + cite(e.get('src', []))
            elif kind == 'correct':
                st = e.get('set', {})
                if 'from' in st: r[0] = ymd(st['from'])
                if 'to' in st: r[6] = ymd(st['to'], True)
                if 'place' in st: r[1] = st['place']
                if 'll' in st: lo, la = st['ll']; r[2], r[3] = round(lo + (360 if lo < 0 else 0), 3), round(la, 3)
                if 'approx' in st: r[5] = bool(st['approx'])
                if st.get('note'): r[4] = (clean(st['note']) + cite(e.get('src', []))).strip() + (' ' + note + cite(e.get('src', [])) if note else '')
                else: r[4] = (note + cite(e.get('src', [])) + ' ' + r[4]).strip()
            elif kind == 'flag':
                r[4] = r[4].rstrip() + ' Morton differs: ' + note + cite(e.get('src', []))
            elif kind == 'drop':
                u['rows'].remove(r)
            applied[kind] += 1
for u in out:
    u['rows'].sort(key=lambda r: r[0])
    # a correction can move a row onto another row's start at the same place: keep one, with both notes and the later end
    dd = []
    for r in u['rows']:
        m = next((k for k in dd if k[0] == r[0] and dist([k[2], k[3]], [r[2], r[3]]) < 150), None)
        if not m: dd.append(r); continue
        if r[4] and r[4] not in m[4]: m[4] = (m[4] + ' ' + r[4]).strip()
        m[5] = m[5] and r[5]; m[6] = max(m[6], r[6])
    u['rows'] = dd
    if u['rows']: u['end'] = max(r[6] for r in u['rows'])
out = [u for u in out if u['rows']]
if applied['confirm'] + applied['correct'] + applied['drop'] + applied['flag'] or missed: print('fact-checks applied:', applied, '; not matched:', missed[:20])
# command links (research/survey/ALLIED-CMD.md) live in data/allied/under.json so that this merge does not wipe them
_uf = os.path.join(R, 'data/allied/under.json')
if os.path.exists(_uf):
    _U = json.load(open(_uf)); _ids = {u['id'] for u in out}
    for u in out:
        if u['id'] in _U.get('under', {}): u['under'] = _U['under'][u['id']]
        for t in _U.get('src', {}).get(u['id'], []):
            if t not in u['src']: u['src'].append(t)
    _miss = [k for k in _U.get('under', {}) if k not in _ids]
    if _miss: print('under.json: no record for', _miss)
json.dump({'group': 'Allied forces', 'forces': out}, open(os.path.join(R, 'data/allied/allied.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'Allied formations,', sum(len(x['rows']) for x in out), 'stations;', dropped, 'rows off the map left out')
import collections; print(collections.Counter(x['nation'] for x in out)); print(collections.Counter(x['sh'] for x in out).most_common(8))
