#!/usr/bin/env python3
"""Step 0-2 of the notes survey: clean, tag and group the evidence.

Reads research/notes/[0-9]*.jsonl and the site data; writes research/survey/:
  notes.jsonl      every note with: _id (file:line), ids (canonical site ids), rank (A-D), read (image|text|text-poor),
                   corrected_by (ids of later notes that correct it), corrects (ids it corrects)
  unmatched.tsv    unit/army names in notes that map to no site id, with counts
  dossiers/<id>.md one file per site entity: what the site says (file path) and every note about it, in date order
  ledger.tsv       one row per note: note id, entities, status (open), by, reason. Updated by later steps.
  index.tsv        entity, kind, file, notes, conflicts, rank A/B notes, region
Run: python3 scripts/survey_prep.py
"""
import json, glob, os, re, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = os.path.join(R, 'research/notes')
OUT = os.path.join(R, 'research/survey')
os.makedirs(os.path.join(OUT, 'dossiers'), exist_ok=True)

# ---- source ranks (fixed for everyone; see research/survey/RULES.md)
RANK = {}
for b in ('senshi-001', 'senshi-027', 'senshi-050', 'senshi-055', 'senshi-073', 'senshi-084', 'senshi-086', 'senshi-089', 'senshi-090',
          'macarthur-2a', 'macarthur-2b', 'he-8years', 'senshi-004', 'senshi-005', 'senshi-015', 'senshi-016', 'senshi-025', 'senshi-030'):
    RANK[b] = 'A'
for b in ('hata-jiten', 'ness-1', 'ness-2', 'rottman-usmc', 'zh-atlas', 'hsu-chang'):
    RANK[b] = 'B'
for b in ('coox-nomonhan', 'glantz-august-storm', 'drea-imperial', 'drea-service', 'hayashi-kogun', 'morton-strategy', 'peattie-battle',
          'vandeven-negotiating', 'vandeven-war', 'li-north-china', 'presseisen', 'best-vol2', 'holland-burma44', 'wood-strategy',
          'guo-zhengmian', 'tm1942', 'tm1944', 'scott-emblems', 'pacificwar-4143'):
    RANK[b] = 'C'
for b in ('dunnigan-encyc', 'pacific-companion', 'edgerton-warriors', 'jowett-1', 'jowett-allies', 'warner1', 'warner2',
          'rottman-conquest', 'rottman-south', 'hartendorp-1', 'hartendorp-2', 'lapham-raiders', 'hunt-behind', 'terraced-hell', 'owens-eyedeep'):
    RANK[b] = 'D'
for b in ('ness-kangzhan', 'qi-nra-yange'):
    RANK[b] = 'B'
# US Army official histories: C for the Japanese side (rank A for US forces); scholarly works on the Philippines and China
for b in ('smith-triumph', 'romanus-mission', 'romanus-command', 'romanus-cbi', 'dorn-sino', 'tarling-rampage', 'villanueva-awaiting',
          'lu-xinbian-2', 'liu-kangri-lunji'):
    RANK[b] = 'C'
# books whose text layer is known to be poor (digit slips): a note read from text is "text-poor"
POOR = {'hata-jiten', 'coox-nomonhan', 'senshi-086', 'senshi-089', 'senshi-090', 'senshi-050', 'senshi-055', 'senshi-084', 'he-8years', 'guo-zhengmian'}

# ---- site entities
ENT = {}   # id -> (kind, file)
NAMES = {}  # normalised name -> id
def nm(s): return re.sub(r'[\s\.\-_,()（）]', '', s.lower())
def addname(s, i):
    if s and nm(s) and nm(s) not in NAMES: NAMES[nm(s)] = i
for f in glob.glob(os.path.join(R, 'data/units/*.json')):
    u = json.load(open(f)); ENT[u['id']] = ('unit', os.path.relpath(f, R)); addname(u.get('name'), u['id']); addname(u.get('ja'), u['id'])
for f in glob.glob(os.path.join(R, 'data/armies/*.json')):
    u = json.load(open(f)); ENT[u['id']] = ('army', os.path.relpath(f, R)); addname(u.get('name'), u['id']); addname(u.get('ja'), u['id'])
for f in glob.glob(os.path.join(R, 'data/forces/*.json')):
    for u in json.load(open(f))['forces']:
        ENT[u['id']] = ('force', os.path.relpath(f, R)); addname(u.get('name'), u['id']); addname(u.get('ja'), u['id'])
for f in glob.glob(os.path.join(R, 'data/china/*.json')):
    try:
        for u in json.load(open(f)).get('units', []):
            ENT[u['id']] = ('china', os.path.relpath(f, R)); addname(u.get('name'), u['id'])
    except Exception: pass
for f in glob.glob(os.path.join(R, 'data/battles/*.json')):
    b = json.load(open(f)); ENT['battle:' + b['id']] = ('battle', os.path.relpath(f, R))
for k, v in {'Kwantung Army': 'kwantung', '関東軍': 'kwantung', 'Korea Army': 'korea', '朝鮮軍': 'korea', 'Taiwan Army': 'taiwan', '台湾軍': 'taiwan',
             'China Garrison Army': 'garrison', '支那駐屯軍': 'garrison', 'North China Area Army': 'nca', '北支那方面軍': 'nca',
             'Central China Area Army': 'cca', '中支那方面軍': 'cca', 'Central China Expeditionary Army': 'ccea', '中支那派遣軍': 'ccea',
             'China Expeditionary Army': 'cea', '支那派遣軍': 'cea', 'Shanghai Expeditionary Army': 'sea', '上海派遣軍': 'sea',
             'South China Area Army': 'scaa', 'Mongolia Garrison Army': 'mongolia', '駐蒙軍': 'mongolia', 'Southern Army': 'southern',
             'Southern Expeditionary Army Group': 'southern', '南方軍': 'southern', 'Burma Area Army': 'burma', 'ビルマ方面軍': 'burma',
             'Imperial Guards Division': 'gd2', '近衛師団': 'gd2', 'Guards Division': 'gd2', 'South Seas Detachment': 'x-southseas', '南海支隊': 'x-southseas',
             'Yasuoka Detachment': 'x-yasuoka', 'Ichiki Detachment': 'x-ichiki', 'Kawaguchi Detachment': 'x-kawaguchi'}.items():
    if v in ENT: NAMES[nm(k)] = v
ORD = r'(\d+)(?:st|nd|rd|th)?'
def pick(*c):
    for x in c:
        if x in ENT: return x
    return None
W = {w: str(i) for i, w in enumerate('First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth Thirteenth Fourteenth Fifteenth Sixteenth Seventeenth Eighteenth Nineteenth Twentieth'.split(), 1)}
def canon(s):
    s = s.strip()
    s = re.sub(r'^(' + '|'.join(W) + r')\b', lambda m: W[m.group(1)], s)
    s = re.sub(r'^Japanese ', '', s)
    if s in ENT: return s
    if 'battle:' + s in ENT: return 'battle:' + s
    k = nm(s)
    if k in NAMES: return NAMES[k]
    m = re.fullmatch(ORD + r' ?(?:Infantry )?Division', s, re.I) or re.fullmatch(r'第(\d+)師団', s) or re.fullmatch(r'(?:f-)?d(\d+)', s)
    if m: return pick('d' + m.group(1), 'f-d' + m.group(1))
    m = re.fullmatch(ORD + r' ?Tank Division', s, re.I) or re.fullmatch(r'戦車第(\d+)師団', s)
    if m: return pick('t' + m.group(1))
    m = re.fullmatch(ORD + r' ?Area Army', s, re.I) or re.fullmatch(r'第(\d+)方面軍', s)
    if m: return pick('aa' + m.group(1))
    m = re.fullmatch(ORD + r' ?Army', s, re.I) or re.fullmatch(r'第(\d+)軍', s)
    if m: return pick('a' + m.group(1))
    m = (re.fullmatch(ORD + r' ?(?:Independent )?Mixed Brigade', s, re.I) or re.fullmatch(r'(?:IMB|imb) ?(\d+)', s)
         or re.fullmatch(ORD + r' IMB', s) or re.fullmatch(r'独立混成第(\d+)旅団', s) or re.fullmatch(r'f-imb(\d+)', s))
    if m: return pick('imb' + m.group(1), 'f-imb' + m.group(1))
    m = re.fullmatch(ORD + r' ?Guards Division', s, re.I) or re.fullmatch(r'近衛第(\d+)師団', s)
    if m: return pick('gd' + m.group(1))
    return None

# ---- notes
notes = []
for f in sorted(glob.glob(os.path.join(N, '[0-9]*.jsonl'))):
    base = os.path.basename(f)[:-6]
    for i, l in enumerate(open(f, encoding='utf8'), 1):
        if not l.strip(): continue
        try: o = json.loads(l)
        except Exception: continue
        o['_id'] = f'{base}:{i}'; o['_file'] = base
        notes.append(o)
unmatched = collections.Counter()
for o in notes:
    ids = []
    for s in (o.get('units') or []) + (o.get('armies') or []):
        if not isinstance(s, str) or not s.strip(): continue
        c = canon(s)
        if c and c not in ids: ids.append(c)
        elif not c: unmatched[s.strip()] += 1
    if o.get('battle'):
        b = 'battle:' + str(o['battle']).strip()
        if b in ENT and b not in ids: ids.append(b)
    o['ids'] = ids
    o['rank'] = RANK.get(o.get('book'), 'C')
    txt = (o.get('note') or '') + ' ' + (o.get('quote') or '')
    img = 'image' in o['_file'] or re.search(r'\b(from|in|on) the (page )?image\b|read from the image|image (shows|confirms|reads)|checked against the image', txt, re.I)
    o['read'] = 'image' if img else ('text-poor' if o.get('book') in POOR else 'text')
    o['corrected_by'] = []; o['corrects'] = []

# ---- corrections: a correction note (category conflict, not against the site) supersedes notes from other files on the same book page
by_page = collections.defaultdict(list)
for o in notes: by_page[(o.get('book'), str(o.get('pdf_page')))].append(o)
for c in notes:
    if not (c.get('category') == 'conflict' and c.get('site') != 'conflicts'): continue
    txt = c.get('note') or ''
    named = set(re.findall(r'(\d{2,3}-[a-z0-9\-]+?)(?:\.jsonl)?[ :]', txt))
    for o in by_page[(c.get('book'), str(c.get('pdf_page')))]:
        if o is c or o['_file'] == c['_file']: continue
        if named and o['_file'] not in named: continue
        if set(o['ids']) & set(c['ids']) or not c['ids'] or named:
            o['corrected_by'].append(c['_id']); c['corrects'].append(o['_id'])

with open(os.path.join(OUT, 'notes.jsonl'), 'w', encoding='utf8') as w:
    for o in notes: w.write(json.dumps(o, ensure_ascii=False) + '\n')
with open(os.path.join(OUT, 'unmatched.tsv'), 'w') as w:
    for k, v in unmatched.most_common(): w.write(f'{v}\t{k}\n')

# ---- battles: notes inside the battle's dates (15 days either side) that name one of its units or its place
BKW = {'nomonhan': r'Nomonhan|Khalkhin|Halha|ノモンハン|Holsten|Bain ?Tsagan', 'changkufeng': r'Changkufeng|Khasan|張鼓峰|Shachaofeng',
       'manchuria45': r'Soviet (invasion|offensive|attack)|August Storm|ソ連軍|対ソ', 'mukden31': r'Mukden Incident|Liutiaohu|柳条湖|満洲事変|Manchurian Incident'}
for f in glob.glob(os.path.join(R, 'data/battles/*.json')):
    b = json.load(open(f)); bid = 'battle:' + b['id']
    bu = set(x.get('unit') for x in b.get('forces', []) if x.get('unit')) | {u for ph in b.get('phases', []) for u in ph.get('units', [])}
    kw = re.compile(BKW.get(b['id'], re.escape(b['title'].split(' (')[0].split(',')[0])), re.I)
    lo, hi = b['from'], b['to']
    import datetime as _d
    lo = (_d.date.fromisoformat(lo[:10]) - _d.timedelta(days=15)).isoformat(); hi = (_d.date.fromisoformat(hi[:10]) + _d.timedelta(days=15)).isoformat()
    for o in notes:
        fr = str(o.get('from') or '')
        txt = (o.get('note') or '') + ' ' + (o.get('place') or '') + ' ' + (o.get('quote') or '')
        inside = fr and lo[:len(fr)] <= fr <= hi
        if bid in o['ids']: continue
        if (inside and (set(o['ids']) & bu or kw.search(txt))) or (kw.search(txt) and b['id'] in BKW):
            o['ids'].append(bid)

# ---- dossiers
TH = {}
for i, (k, f) in ENT.items():
    if k == 'unit':
        u = json.load(open(os.path.join(R, f))); TH[i] = ' '.join(sorted({s.get('th', '') for s in u.get('stays', [])}))
    elif k == 'army':
        u = json.load(open(os.path.join(R, f))); TH[i] = u.get('theatre') or u.get('th') or ''
# a note goes to every unit, force, Chinese unit or battle it names; to an army only if no lower formation
# in the note is a site entity, or if it is about the army itself (commander, formation, strength, decision)
TOP = {'kwantung', 'cea', 'southern', 'nca', 'gdc', 'ihq', 'korea', 'taiwan', 'burma'}
ARMYCAT = {'commander', 'formation', 'strength', 'decision', 'conflict', 'territory'}
def lvl(i):
    k = ENT[i][0]
    if k in ('unit', 'force', 'china'): return 0
    if k == 'battle': return 1
    return 3 if i in TOP else (2 if i.startswith('aa') else 1)
by = collections.defaultdict(list)
for o in notes:
    low = min((lvl(i) for i in o['ids']), default=9)
    for i in o['ids']:
        if lvl(i) <= 1 or lvl(i) == low or o.get('category') in ARMYCAT or o.get('site') == 'conflicts': by[i].append(o)
def dk(o): return (str(o.get('from') or '9999'), o['rank'])
idx = []
for i, L in by.items():
    kind, f = ENT[i]
    L.sort(key=dk)
    nconf = sum(1 for o in L if o.get('site') == 'conflicts')
    ab = sum(1 for o in L if o['rank'] in 'AB')
    idx.append((i, kind, f, len(L), nconf, ab, TH.get(i, ''), len([1 for k in range(0, len(L), 300)]) if len(L) > 360 else 1))
    SL = 300
    parts = [L[k:k + SL] for k in range(0, len(L), SL)] if len(L) > SL + 60 else [L]
    for pn, part in enumerate(parts, 1):
      nm_ = i.replace(':', '_') + (f'.part{pn}' if len(parts) > 1 else '')
      rng = f" (part {pn} of {len(parts)}: {part[0].get('from') or '?'} to {part[-1].get('from') or 'undated'})" if len(parts) > 1 else ''
      with open(os.path.join(OUT, 'dossiers', nm_ + '.md'), 'w', encoding='utf8') as w:
        w.write(f'# Dossier: {i} ({kind}){rng}\n\nSite data: {f}\nNotes: {len(L)}; conflicts with the site: {nconf}; rank A/B notes: {ab}\n\n'
                'Line format: [note id] from→to | book p.page (pdf) | rank, read | category, site | place | note | "quote"\n'
                'SUPERSEDED = a later note corrects this one: use the correction. conf = confidence.\n\n')
        for o in part:
            flag = ' SUPERSEDED by ' + ','.join(o['corrected_by']) if o['corrected_by'] else ''
            q = (o.get('quote') or '').replace('\n', ' ')
            w.write(f"- [{o['_id']}] {o.get('from') or '?'}→{o.get('to') or ''} | {o.get('book')} p.{o.get('page')} (pdf {o.get('pdf_page')}) | "
                    f"{o['rank']}, {o['read']} | {o.get('category')}, {o.get('site')}, conf {o.get('confidence')} | {o.get('place') or ''} | "
                    f"{(o.get('note') or '').replace(chr(10), ' ')}{(' | \"' + q[:300] + '\"') if q else ''}"
                    f"{(' | conflict: ' + str(o.get('conflict'))) if o.get('conflict') else ''}{flag}\n")
idx.sort(key=lambda x: -x[3])
with open(os.path.join(OUT, 'index.tsv'), 'w') as w:
    w.write('id\tkind\tfile\tnotes\tconflicts\trankAB\ttheatres\tparts\n')
    for r in idx: w.write('\t'.join(map(str, r)) + '\n')

# ---- ledger (kept if it exists: only new notes are added)
lp = os.path.join(OUT, 'ledger.tsv'); have = set()
if os.path.exists(lp):
    for l in open(lp): have.add(l.split('\t')[0])
with open(lp, 'a') as w:
    if not have: w.write('note\tentities\tstatus\tby\treason\n')
    for o in notes:
        if o['_id'] not in have:
            st = 'superseded' if o['corrected_by'] else 'open'
            w.write(f"{o['_id']}\t{' '.join(o['ids'])}\t{st}\tprep\t{'corrected by ' + ','.join(o['corrected_by']) if o['corrected_by'] else ''}\n")

c = collections.Counter(o['read'] for o in notes); r = collections.Counter(o['rank'] for o in notes)
print(f"{len(notes)} notes; with a site id {sum(1 for o in notes if o['ids'])}; superseded {sum(1 for o in notes if o['corrected_by'])}; "
      f"read {dict(c)}; rank {dict(sorted(r.items()))}; dossiers {len(by)}; unmatched names {len(unmatched)} ({sum(unmatched.values())} mentions)")
