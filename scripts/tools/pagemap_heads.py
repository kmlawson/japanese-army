import os,re,sys,collections
d=sys.argv[1];F=sorted(f for f in os.listdir(d) if re.match(r'p\d{4}\.txt$',f))
det={}
for f in F:
    n=int(f[1:5]);L=[l.strip() for l in open(os.path.join(d,f),errors='ignore').read().splitlines() if l.strip()]
    if not L:continue
    for l in (L[:2]+L[-2:]):
        m=re.match(r'^(\d{1,3})\s+[A-Z][A-Za-z\'’ ,.&:-]{3,60}(?:\d{4}-\d{2})?$',l) or re.match(r'^[A-Z][A-Za-z\'’ ,.&:-]{3,60}\s+(\d{1,3})$',l) or re.match(r'^(\d{1,3})$',l)
        if m:
            v=int(m.group(1))
            if 0<v<=n:det[n]=v;break
# consensus offset per page: nearest detected neighbours agreeing
out=[];runs=collections.OrderedDict()
offs={n:n-v for n,v in det.items()}
for f in F:
    n=int(f[1:5])
    if n in offs:
        # accept if a neighbour within 6 pages has same offset
        ok=any(offs.get(m)==offs[n] for m in range(n-6,n+7) if m!=n)
        if ok: out.append((n,n-offs[n],'')) ;continue
    # infer from nearest confirmed
    best=None
    for dd in range(1,15):
        for m in (n-dd,n+dd):
            if m in offs and any(offs.get(x)==offs[m] for x in range(m-6,m+7) if x!=m): best=offs[m];break
        if best is not None:break
    out.append((n,(n-best) if best is not None and n-best>0 else None,'?'))
with open(os.path.join(d,'_pages.tsv'),'w') as fh:
    for n,v,q in out: fh.write(f'p{n:04d}\t{v if v else "front/unnumbered"}{q if v else "?"}\n')
c=collections.Counter(n-v for n,v,q in out if v and not q)
print(d,'confirmed',sum(1 for x in out if x[1] and not x[2]),'of',len(out),'offsets',c.most_common(6))
