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
    if not v or v['verdict'] not in ('ok', 'fix'): refused.append((i, 'checker: ' + (v['verdict'] + ' ' + v.get('reason', '') if v else 'no verdict'))); continue
    new = v['new'] if v['verdict'] == 'fix' and 'new' in v else c.get('new')
    f = os.path.join(R, c['file'])
    if f not in files: files[f] = json.load(open(f))
    try:
        cur, k = walk(files[f], c['path']); k = key(cur, k)
        if c['op'] == 'set':
            if cur[k] != c.get('old'): refused.append((i, f'old value differs: {str(cur[k])[:80]}')); continue
            cur[k] = new
        elif c['op'] == 'remove':
            if cur[k] != c.get('old'): refused.append((i, 'old value differs')); continue
            del cur[k]
        elif c['op'] == 'insert': cur.insert(k, new)
        elif c['op'] == 'append':
            tgt = cur[k] if not isinstance(cur, list) else cur
            if isinstance(cur, dict) and k not in cur: cur[k] = []; tgt = cur[k]
            if new in tgt: refused.append((i, 'already there')); continue
            tgt.append(new)
        else: refused.append((i, 'unknown op')); continue
        done.append(i)
    except Exception as e:
        refused.append((i, f'path error {e!r}'))
if not dry:
    for f, d in files.items():
        raw = open(f).read(); L2 = raw.split('\n')[1] if '\n' in raw else ''
        ind = len(L2) - len(L2.lstrip(' ')) or None
        out = json.dumps(d, ensure_ascii=False, indent=ind) if ind else json.dumps(d, ensure_ascii=False)
        open(f, 'w').write(out + ('\n' if raw.endswith('\n') else ''))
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
