#!/usr/bin/env python3
"""Gather every reading note into one evidence set, in research/notes/_assembled/.

Writes:
  all.jsonl          every note, with its source file and a stable id (file:line)
  by_entity.json     notes grouped by site id (units, armies, Chinese ids) or by name if the site has no id
  corrections.md     notes that correct an earlier note (from image checks)
  conflicts.md       every note that conflicts with the site, grouped by the entity it concerns
  territory.md       every territory note, in date order
  battles.md         notes tagged with a battle, by battle and date
  coverage.md        per book: notes, pages with text, share of pages noted, unread stretches
  digests.md         every reader's one-page summary, concatenated
  summary.md         counts by book, file, category and confidence
"""
import json, glob, os, re, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = os.path.join(R, 'research/notes')
OUT = os.path.join(N, '_assembled')
os.makedirs(OUT, exist_ok=True)

ids = set()
for d in ('units', 'armies'):
    for f in glob.glob(os.path.join(R, 'data', d, '*.json')):
        ids.add(os.path.basename(f)[:-5])
for f in glob.glob(os.path.join(R, 'data/china/*.json')):
    try:
        for u in json.load(open(f)).get('units', []):
            ids.add(u['id'])
    except Exception:
        pass

notes, bad = [], []
for f in sorted(glob.glob(os.path.join(N, '*.jsonl'))):
    for i, l in enumerate(open(f, encoding='utf8'), 1):
        if not l.strip():
            continue
        try:
            o = json.loads(l)
        except Exception:
            bad.append(f'{os.path.basename(f)}:{i}')
            continue
        o['_id'] = f'{os.path.basename(f)[:-6]}:{i}'
        notes.append(o)

def dkey(o):
    return str(o.get('from') or '9999')

def cite(o):
    return f"{o.get('book')} p.{o.get('page')} (pdf {o.get('pdf_page')})"

with open(os.path.join(OUT, 'all.jsonl'), 'w', encoding='utf8') as w:
    for o in notes:
        w.write(json.dumps(o, ensure_ascii=False) + '\n')

ent = collections.defaultdict(list)
for o in notes:
    for k in (o.get('units') or []) + (o.get('armies') or []):
        if isinstance(k, str) and k.strip():
            ent[k.strip()].append(o['_id'])
json.dump({'known_ids': {k: v for k, v in sorted(ent.items()) if k in ids},
           'names_without_site_id': {k: v for k, v in sorted(ent.items(), key=lambda x: -len(x[1])) if k not in ids}},
          open(os.path.join(OUT, 'by_entity.json'), 'w'), ensure_ascii=False, indent=0)

conf = [o for o in notes if o.get('site') == 'conflicts']
# corrections: notes from the image-checking readers that fix an earlier NOTE rather than the site
corr = [o for o in notes if o.get('category') == 'conflict' and o.get('site') != 'conflicts']
with open(os.path.join(OUT, 'corrections.md'), 'w', encoding='utf8') as w:
    w.write(f'# Corrections to earlier notes ({len(corr)})\n\nLater readers (mostly reading page images) found these earlier notes wrong. Prefer the correction.\n\n')
    for o in sorted(corr, key=lambda o: o['_id']):
        w.write(f"- {cite(o)} · {(o.get('conflict') or o.get('note') or '').strip()} [{o['_id']}]\n")
grp = collections.defaultdict(list)
for o in conf:
    ks = [k for k in (o.get('units') or []) + (o.get('armies') or []) if isinstance(k, str)]
    grp[(ks[0] if ks else (o.get('battle') or (o.get('territory') or {}).get('place') or '(general)'))].append(o)
with open(os.path.join(OUT, 'conflicts.md'), 'w', encoding='utf8') as w:
    w.write(f'# Notes that conflict with the site ({len(conf)})\n\nGrouped by the first unit/army named. Each line: date, source, what the site says vs the book, note id.\n\n')
    for k in sorted(grp, key=lambda k: (k not in ids, k)):
        w.write(f'## {k}{"" if k in ids else " (no site id)"}\n')
        for o in sorted(grp[k], key=dkey):
            w.write(f"- {o.get('from') or ''} · {cite(o)} · {o.get('confidence')} · {(o.get('conflict') or o.get('note') or '').strip()} [{o['_id']}]\n")
        w.write('\n')

ter = sorted([o for o in notes if o.get('territory')], key=dkey)
with open(os.path.join(OUT, 'territory.md'), 'w', encoding='utf8') as w:
    w.write(f'# Territory notes ({len(ter)})\n\n')
    for o in ter:
        t = o['territory']
        w.write(f"- {o.get('from') or '?'}{'–'+o['to'] if o.get('to') else ''} · {t.get('place')} · {t.get('holder','')} {t.get('change')} · {cite(o)} · {o.get('site')} [{o['_id']}]\n")

bat = collections.defaultdict(list)
for o in notes:
    if o.get('battle'):
        bat[o['battle']].append(o)
with open(os.path.join(OUT, 'battles.md'), 'w', encoding='utf8') as w:
    for b in sorted(bat):
        w.write(f'## {b} ({len(bat[b])})\n')
        for o in sorted(bat[b], key=dkey):
            w.write(f"- {o.get('from') or ''} · {cite(o)} · {o.get('note','').strip()[:300]} [{o['_id']}]\n")
        w.write('\n')

pages = collections.defaultdict(set)
for o in notes:
    for m in re.findall(r'\d+', str(o.get('pdf_page') or ''))[:2]:
        pages[o.get('book')].add(int(m))
with open(os.path.join(OUT, 'coverage.md'), 'w', encoding='utf8') as w:
    w.write('# Coverage by book\n\nA page counts as noted if a note cites it or a neighbouring page. Pages with under 800 bytes of text are ignored; unread stretches of 8+ pages are listed (many are front matter, endnotes, bibliography or index).\n\n| book | notes | text pages | noted | unread stretches (pdf) |\n|---|---|---|---|---|\n')
    cnt = collections.Counter(o.get('book') for o in notes)
    for b in sorted(os.listdir(os.path.join(R, 'research/booktext'))):
        d = os.path.join(R, 'research/booktext', b)
        if not os.path.isdir(d):
            continue
        tp = [int(p[1:5]) for p in sorted(os.listdir(d)) if re.match(r'p\d{4}\.txt$', p) and os.path.getsize(os.path.join(d, p)) >= 800]
        hit = lambda k: any(abs(k - q) <= 1 for q in pages[b])
        gaps, s, prev = [], None, None
        for k in tp:
            if not hit(k):
                s = k if s is None else s
                prev = k
            elif s is not None:
                gaps.append((s, prev)); s = None
        if s is not None:
            gaps.append((s, prev))
        cov = f'{100*sum(map(hit, tp))/len(tp):.0f}%' if tp else 'epub'
        w.write(f"| {b} | {cnt[b]} | {len(tp) or '-'} | {cov} | {', '.join(f'{a}-{z}' for a, z in gaps if z - a >= 8)} |\n")

with open(os.path.join(OUT, 'summary.md'), 'w', encoding='utf8') as w:
    w.write(f'# Reading notes: summary\n\n{len(notes)} notes from {len(glob.glob(os.path.join(N, "*.jsonl")))} files. Unparseable lines: {len(bad)} {bad[:10]}\n\n')
    for lab, key in (('By book', 'book'), ('By category', 'category'), ('By relation to site', 'site'), ('By confidence', 'confidence')):
        w.write(f'## {lab}\n')
        for k, v in collections.Counter(o.get(key) for o in notes).most_common():
            w.write(f'- {k}: {v}\n')
        w.write('\n')
    w.write('## By file\n')
    for k, v in sorted(collections.Counter(o['_id'].split(':')[0] for o in notes).items()):
        w.write(f'- {k}: {v}\n')
    w.write(f"\n## Entities\n- with site ids: {sum(1 for k in ent if k in ids)}\n- named without a site id: {sum(1 for k in ent if k not in ids)}\n- conflicts with the site: {len(conf)}\n- corrections to earlier notes: {len(corr)}\n- territory notes: {len(ter)}\n- battle-tagged notes: {sum(map(len, bat.values()))}\n")

with open(os.path.join(OUT, 'digests.md'), 'w', encoding='utf8') as w:
    w.write("# Readers' summaries\n\nEach reader's one-page summary (page offsets, best findings, conflicts, unread pages), in file order.\n")
    for f in sorted(glob.glob(os.path.join(N, '[0-9]*.md'))):
        w.write('\n---\n\n# ' + os.path.basename(f) + '\n\n' + open(f, encoding='utf8').read().strip() + '\n')

print(f'{len(notes)} notes, {len(conf)} conflicts, {len(ter)} territory, {len(ent)} entities; bad lines {len(bad)} -> {OUT}')
