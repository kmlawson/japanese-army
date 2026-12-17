#!/usr/bin/env python3
"""Apply a checked survey patch. Usage: python3 scripts/survey_apply.py research/survey/patches/<batch>.json [--dry]
Applies only changes the matching verdicts file (research/survey/verdicts/<batch>.json) marks ok, or fix (with the checker's value).
Refuses a set/remove whose "old" no longer matches. Updates research/survey/ledger.tsv and appends to research/survey/applied.log."""
import json, os, re, sys, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pf = sys.argv[1]; dry = '--dry' in sys.argv
P = json.load(open(pf)); batch = P['batch']
vf = os.path.join(R, 'research/survey/verdicts', os.path.basename(pf))
if '--self' in sys.argv: V = {i: {'i': i, 'verdict': 'ok'} for i in range(len(P['changes']))}; dry = True
else:
    V = {v['i']: v for v in json.load(open(vf))['verdicts']} if os.path.exists(vf) else None
    if V is None: sys.exit('no verdicts file ' + vf)

def walk(doc, path):
    parts = [p for p in path.split('/') if p != '']
    cur = doc
    for p in parts[:-1]: cur = step(cur, p)
    return cur, parts[-1]
def step(cur, p):
    m = re.fullmatch(r'\[id=(.+)\]', p)
    if m:
        for x in cur:
            if isinstance(x, dict) and x.get('id') == m.group(1): return x
        raise KeyError(p)
    return cur[int(p)] if isinstance(cur, list) else cur[p]
def key(cur, k):
    if isinstance(cur, list):
        m = re.fullmatch(r'\[id=(.+)\]', k)
        if m: return next(i for i, x in enumerate(cur) if isinstance(x, dict) and x.get('id') == m.group(1))
        return len(cur) if k == '-' else int(k)
    return k

files = {}; done = []; refused = []
for i, c in enumerate(P['changes']):
    v = V.get(i)
    if v and v['verdict'] == 'uncertain' and v.get('text'):
        # the checker demoted a change that fails the bar: record the disagreement on the entity instead
        parts = c['path'].split('/'); base = '/'.join(parts[:2]) if parts[0] == 'forces' else ''
        c = dict(c, op='append', path=(base + '/uncertain') if base else 'uncertain'); v = dict(v, verdict='fix', new=v['text'])
    if not v or v['verdict'] not in ('ok', 'fix'): refused.append((i, 'checker: ' + (v['verdict'] + ' ' + v.get('reason', '') if v else 'no verdict'))); continue
    new = v['new'] if v['verdict'] == 'fix' and 'new' in v else c.get('new')
    if isinstance(c.get('new'), dict) and isinstance(new, str) and v['verdict'] == 'fix':
        fld = [k for k in ('text', 'note') if k in c['new']]
        if len(fld) == 1: new = dict(c['new'], **{fld[0]: new})
    if c['op'] in ('append', 'insert', 'set') and c.get('new') is not None and type(new) is not type(c.get('new')) and not v.get('text'):
        refused.append((i, f"checker's fix is a {type(new).__name__} but the change needs a {type(c.get('new')).__name__}: merge by hand")); continue
    f = os.path.join(R, c['file'])
    if f not in files: files[f] = json.load(open(f))
    try:
        try:
            cur, k = walk(files[f], c['path']); k = key(cur, k)
            here = cur.get(k) if isinstance(cur, dict) and c['op'] == 'set' and c.get('old') is None else cur[k]
        except (IndexError, KeyError):
            if c['op'] not in ('set', 'remove'): raise
            cur, k, here = None, None, object()
        if c['op'] in ('set', 'remove') and here != c.get('old'):
            # an earlier batch may have re-sorted the list: find the one entry whose value still equals "old"
            parts = c['path'].split('/'); num = [j for j, x in enumerate(parts) if x.isdigit()]
            if num:
                j = num[0]; base, _ = walk(files[f], '/'.join(parts[:j]) + '/x'); hits = []
                for n in range(len(base) if isinstance(base, list) else 0):
                    try:
                        c2, k2 = walk(files[f], '/'.join(parts[:j] + [str(n)] + parts[j + 1:])); k2 = key(c2, k2)
                        if c2[k2] == c.get('old'): hits.append((c2, k2))
                    except Exception: pass
                if len(hits) == 1: cur, k = hits[0]
            if cur is None: raise IndexError('path not found and no single entry holds the old value')
        if c['op'] == 'set':
            if (cur.get(k) if isinstance(cur, dict) else cur[k]) != c.get('old'): refused.append((i, f'old value differs: {str(cur.get(k) if isinstance(cur, dict) else cur[k])[:80]}')); continue
            cur[k] = new
        elif c['op'] == 'remove':
            if cur[k] != c.get('old'): refused.append((i, 'old value differs')); continue
            del cur[k]
        elif c['op'] == 'insert': cur.insert(k, new)
        elif c['op'] == 'append':
            if isinstance(cur, dict) and k not in cur: cur[k] = []
            tgt = cur[k] if not isinstance(cur, list) else cur
            if new in tgt: refused.append((i, 'already there')); continue
            tgt.append(new)
        else: refused.append((i, 'unknown op')); continue
        done.append(i)
    except Exception as e:
        refused.append((i, f'path error {e!r}'))
def k_(v): return str(v or '').lstrip('~')
def tidy(d):
    # keep dated lists in date order (stable), so appended entries land in place
    for key, fld in (('stays', 'from'), ('story', 'date'), ('orbat', 'date'), ('commanders', 'from'), ('periods', 'from'), ('parents', 'from')):
        L = d.get(key) if isinstance(d, dict) else None
        if isinstance(L, list) and all(isinstance(x, dict) and x.get(fld) for x in L): L.sort(key=lambda x: k_(x[fld]))
    # every inline citation should also be in the entity's sources list
    if isinstance(d, dict) and isinstance(d.get('sources'), list):
        txt = json.dumps({k: v for k, v in d.items() if k != 'sources'}, ensure_ascii=False)
        for t in re.findall(r'\[\[((?:bk|ja|en):[^\]]+)\]\]', txt):
            for one in re.split(r';\s*', t):
                if one not in d['sources']: d['sources'].append(one)
    if isinstance(d, dict) and isinstance(d.get('forces'), list):
        for x in d['forces']:
            if isinstance(x, dict) and isinstance(x.get('rows'), list) and all(isinstance(r, list) and r for r in x['rows']): x['rows'].sort(key=lambda r: k_(r[0]))
            if isinstance(x, dict) and isinstance(x.get('src'), list):
                txt = json.dumps({k: v for k, v in x.items() if k != 'src'}, ensure_ascii=False)
                for t in re.findall(r'\[\[((?:bk|ja|en):[^\]]+)\]\]', txt):
                    for one in re.split(r';\s*', t):
                        if one not in x['src']: x['src'].append(one)
if not dry:
    for d in files.values(): tidy(d)
    for f, d in files.items():
        raw = open(f).read(); L2 = raw.split('\n')[1] if '\n' in raw else ''
        ind = len(L2) - len(L2.lstrip(' ')) or None
        out = json.dumps(d, ensure_ascii=False, indent=ind) if ind else json.dumps(d, ensure_ascii=False)
        open(f, 'w').write(out + ('\n' if raw.endswith('\n') else ''))
    # new gazetteer places named by the patch (only names the gazetteer lacks)
    if P.get('places'):
        gp = os.path.join(R, 'data/gazetteer.js'); g = open(gp).read(); head, tail = g.split('\n`.trim()', 1)
        have = {m.group(1) for m in re.finditer(r'(?:^|[;\n])([^;\n]+?) -?[\d.]+ -?[\d.]+(?=;|$)', head, re.M)}
        add = [f"{x['name']} {round(float(x['lon']), 3)} {round(float(x['lat']), 3)}" for x in P['places'] if x['name'] not in have]
        if add: open(gp, 'w').write(head + '\n' + ';'.join(add) + '\n`.trim()' + tail); print('gazetteer: added', ', '.join(add))
    lp = os.path.join(R, 'research/survey/ledger.tsv'); L = open(lp).read().splitlines(); pos = {l.split('\t')[0]: n for n, l in enumerate(L)}
    for e in P.get('ledger', []):
        n = pos.get(e['note'])
        if n is None: continue
        a = L[n].split('\t'); st = e['status']
        if st == 'used' and not any(e['note'] in P['changes'][j].get('notes', []) for j in done): st = 'deferred'; e['reason'] = (e.get('reason', '') + ' (change not applied)').strip()
        if a[2] in ('used',) and st != 'used': continue
        a[2], a[3], a[4] = st, batch, e.get('reason', '').replace('\t', ' ')
        L[n] = '\t'.join(a)
    open(lp, 'w').write('\n'.join(L) + '\n')
    with open(os.path.join(R, 'research/survey/applied.log'), 'a') as w:
        for i in done: c = P['changes'][i]; w.write(f"{batch}\t{i}\tapplied\t{c['file']}\t{c['op']} {c['path']}\t{json.dumps(V[i]['new'] if V[i]['verdict']=='fix' and 'new' in V[i] else c.get('new'), ensure_ascii=False)[:200]}\n")
        for i, r in refused: c = P['changes'][i]; w.write(f"{batch}\t{i}\trefused\t{c['file']}\t{c['op']} {c['path']}\t{r}\n")
print(f"{batch}: {len(done)} applied, {len(refused)} refused" + (' (dry run)' if dry else ''))
for i, r in refused: print('  refused', i, P['changes'][i]['path'], '-', r[:150])
