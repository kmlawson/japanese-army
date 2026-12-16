#!/usr/bin/env python3
"""Check reading-note files: JSON, required fields, page references that exist, known ids."""
import json,sys,re,os,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT=set('formation station strength event decision commander doctrine equipment life losses warcrime territory symbol conflict'.split())
BAT={None,*'guadalcanal tarawa marshalls marianas peleliu philippines-1941 philippines-1944 iwojima okinawa newguinea'.split()}
D=re.compile(r'^(1[6-9]\d\d)(-\d\d(-\d\d)?)?$')
for f in sys.argv[1:]:
    bad=n=0;c=collections.Counter()
    for i,l in enumerate(open(f,encoding='utf8'),1):
        if not l.strip():continue
        n+=1;e=[]
        try:o=json.loads(l)
        except Exception as x:print(f'{f}:{i} bad JSON {x}');bad+=1;continue
        for k in('book','pdf_page','page','category','note','site','confidence'):
            if not o.get(k):e.append('missing '+k)
        if o.get('category') not in CAT:e.append('category '+str(o.get('category')))
        if o.get('battle') not in BAT:e.append('battle '+str(o.get('battle')))
        for k in('from','to'):
            if o.get(k) and not D.match(str(o[k])):e.append(f'{k} {o[k]}')
        for k in('units','armies'):
            if not isinstance(o.get(k,[]),list):e.append(k+' must be a list')
        if o.get('quote') and len(o['quote'].split())>25:e.append('quote over 25 words')
        if o.get('site') not in('new','adds','confirms','conflicts'):e.append('site '+str(o.get('site')))
        if o.get('site')=='conflicts' and not o.get('conflict'):e.append('conflict text missing')
        t=o.get('territory')
        if t is not None and not(isinstance(t,dict) and t.get('place') and t.get('change')):e.append('territory')
        b=os.path.join(R,'research/booktext',str(o.get('book')))
        if not os.path.isdir(b):e.append('unknown book '+str(o.get('book')))
        elif o.get('book') not in('drea-imperial','vandeven-war','holland-burma44'):
            for p in re.findall(r'\d+',str(o.get('pdf_page'))):
                if not os.path.exists(f'{b}/p{int(p):04d}.txt'):e.append('no such pdf page '+p)
        if e:bad+=1;print(f'{f}:{i} '+'; '.join(e))
        c[o.get('category')]+=1
    print(f'{f}: {n} notes, {bad} with problems',dict(c))
