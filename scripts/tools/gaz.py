#!/usr/bin/env python3
"""Look a place up in the local GeoNames files. Usage: gaz.py NAME [NAME...] [--cc RU,MN,CN,KP,KR,JP] [--near LON,LAT]
Matches the name, ascii name and alternate names (case and accents ignored). Prints name, country, lon, lat, feature code, population,
and the distance from --near if given. Several hits with one name are common: pick by country and by distance from where the text puts it."""
import sys,re,math,unicodedata
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','research','geonames')+'/'
FILES=['cities500.txt','MN.txt','CN.txt','KP.txt','KR.txt','JP.txt']
def norm(s):
    s=unicodedata.normalize('NFKD',s);s=''.join(c for c in s if not unicodedata.combining(c));return re.sub(r'[^a-z0-9]','',s.lower())
a=sys.argv[1:];cc=None;near=None
if '--cc' in a: i=a.index('--cc');cc=set(a[i+1].split(','));del a[i:i+2]
if '--near' in a: i=a.index('--near');near=tuple(map(float,a[i+1].split(',')));del a[i:i+2]
want={norm(x):x for x in a}
def km(lo1,la1,lo2,la2): return 6371*math.acos(min(1,max(-1,math.sin(math.radians(la1))*math.sin(math.radians(la2))+math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.cos(math.radians(lo1-lo2)))))
seen=set();hits={k:[] for k in want}
for fn in FILES:
    for l in open(D+fn,encoding='utf-8'):
        f=l.rstrip('\n').split('\t')
        if len(f)<15: continue
        if cc and f[8] not in cc: continue
        names={norm(f[1]),norm(f[2]),*(norm(x) for x in f[3].split(','))}
        for k in want:
            if k in names and f[0] not in seen:
                seen.add(f[0]);hits[k].append((f[1],f[8],float(f[5]),float(f[4]),f[7],int(f[14] or 0)))
for k,v in hits.items():
    print('##',want[k],len(v),'hits')
    if near: v.sort(key=lambda r:km(near[0],near[1],r[2],r[3]))
    else: v.sort(key=lambda r:(r[4][:3]!='PPL',-r[5]))
    for r in v[:8]: print('  %s\t%s\t%.3f\t%.3f\t%s\tpop %d%s'%(r[0],r[1],r[2],r[3],r[4],r[5],'\t%d km'%km(near[0],near[1],r[2],r[3]) if near else ''))
